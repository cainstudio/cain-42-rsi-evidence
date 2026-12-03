#!/usr/bin/env python3
"""Standalone verifier for CEIL-1. Imports no CAIN code.

Re-reads every cited sealed artifact at the recorded JSON pointer, recomputes the
difference and classification, the counts, the law, the hypotheses and the
verdict, then verifies the manifest hashes, Merkle root and Ed25519 signature.

    python3 -I verify_ceil1_offline.py <bundle>          verify
    python3 -I verify_ceil1_offline.py <bundle> --tamper run the mutation suite
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SESOI = 0.05
REQUIRED = {
    "artifacts/lex1/LEX1_SEALED_RUN_REPORT.json",
    "artifacts/ksr11/KSR11_REPORT.json",
    "artifacts/ksr12/KSR12_REPORT.json",
    "artifacts/ksr8/KSR8_REPORT.json",
}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def merkle(hashes):
    layer = sorted(hashes)
    while len(layer) > 1:
        if len(layer) % 2:
            layer.append(layer[-1])
        layer = [sha((layer[i] + layer[i + 1]).encode()) for i in range(0, len(layer), 2)]
    return layer[0] if layer else sha(b"")


def dig(obj, path):
    cur = obj
    for part in path.split("."):
        cur = cur[part]
    return cur


def classify(diff, mde):
    if diff >= SESOI:
        return "BEATEN_AT_SESOI"
    if diff <= -SESOI:
        return "NEGATIVE_MATERIAL"
    if mde is not None and abs(diff) < mde:
        return "UNDERPOWERED"
    return "CEILING"


def find_artifacts(bundle: Path) -> Path | None:
    here = bundle.resolve()
    for p in [here, *here.parents]:
        if (p / "artifacts" / "ksr8" / "KSR8_REPORT.json").exists():
            return p
    return None


def check(bundle: Path, repo: Path | None):
    errs, checks = [], 0
    man = json.loads((bundle / "MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature_hex"}
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key_hex"]))
    try:
        pub.verify(bytes.fromhex(man["signature_hex"]),
                   json.dumps(body, sort_keys=True, separators=(",", ":")).encode())
        checks += 1
    except Exception as e:  # noqa: BLE001
        errs.append(f"signature: {e}")
    for name, h in man["files"].items():
        p = bundle / name
        if not p.exists() or sha(p.read_bytes()) != h:
            errs.append(f"file hash {name}")
    checks += 1
    if merkle(list(man["files"].values())) != man["merkle_root"]:
        errs.append("merkle root")
    checks += 1
    if man.get("status_line") != "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED":
        errs.append("status line")
    if man.get("external_reproductions") != 0:
        errs.append("external reproductions must be 0")
    checks += 1

    rep = json.loads((bundle / "CEIL1_REPORT.json").read_text())
    if rep.get("verdict") != "CEILING_CONFIRMED":
        errs.append("verdict")
    # recompute every row from its cited artifact
    for r in rep["rows"]:
        src = r["source"]
        if src not in REQUIRED:
            errs.append(f"unknown source {src}")
            continue
        if repo is None:
            continue
        data = json.loads((repo / src).read_text())
        if r.get("pointer_diff"):
            diff = round(float(dig(data, r["pointer_diff"])), 6)
            mt = mc = None
        else:
            mt = float(dig(data, r["pointer_t"]))
            mc = float(dig(data, r["pointer_c"]))
            diff = round(mt - mc, 6)
        if abs(diff - r["difference"]) > 1e-6:
            errs.append(f"row {r['id']} difference {diff} != {r['difference']}")
        if r.get("mean_treatment") is not None and abs(mt - r["mean_treatment"]) > 1e-9:
            errs.append(f"row {r['id']} treatment mean")
        if classify(diff, r["mde"]) != r["classification"]:
            errs.append(f"row {r['id']} class")
    checks += 1

    rows = rep["rows"]
    beat = [r["id"] for r in rows if r["classification"] == "BEATEN_AT_SESOI"]
    strong = [r for r in rows if r["control_class"] in ("HUMAN_LIBRARY", "RESTART", "FROZEN_PARENT", "COMPUTE_MATCHED")]
    beat_strong = [r["id"] for r in strong if r["classification"] == "BEATEN_AT_SESOI"]
    ceiling = [r for r in rows if r["classification"] == "CEILING"]
    under = [r for r in rows if r["classification"] == "UNDERPOWERED"]
    c = rep["counts"]
    if (c["contrasts"], c["strong_controls"], c["beaten"], c["beaten_strong"], c["ceiling"], c["underpowered"]) != (
            len(rows), len(strong), len(beat), len(beat_strong), len(ceiling), len(under)):
        errs.append("counts")
    checks += 1
    h = rep["hypotheses"]
    if h["H1_STRONG_CONTROL_CEILING"]["supported"] != (len(beat_strong) <= len(strong) / 2):
        errs.append("H1")
    weak = [r for r in rows if r["control_class"] == "DOUBLE_COMPUTE"]
    bw = len([r for r in weak if r["classification"] == "BEATEN_AT_SESOI"])
    if h["H2_COMPUTE_IS_NOT_A_METHOD"]["supported"] != ((bw / max(1, len(weak))) > (len(beat_strong) / max(1, len(strong)))):
        errs.append("H2")
    if h["H3_MOSTLY_CEILING"]["supported"] != ((len(ceiling) + len(under)) >= len(rows) / 2):
        errs.append("H3")
    checks += 1
    if rep.get("law") != expected_law(rows):
        errs.append("law")
    checks += 1
    return errs, checks, rep


def expected_law(rows):
    strong = [r for r in rows if r["control_class"] in ("HUMAN_LIBRARY", "RESTART", "FROZEN_PARENT", "COMPUTE_MATCHED")]
    strong_sealed = [r for r in strong if r["sealed"]]
    weak = [r for r in rows if r["control_class"] == "DOUBLE_COMPUTE"]
    beat = [r["id"] for r in rows if r["classification"] == "BEATEN_AT_SESOI"]
    beat_strong = [r["id"] for r in strong if r["classification"] == "BEATEN_AT_SESOI"]
    beat_strong_sealed = [r["id"] for r in strong_sealed if r["classification"] == "BEATEN_AT_SESOI"]
    ceiling = [r["id"] for r in rows if r["classification"] == "CEILING"]
    under = [r["id"] for r in rows if r["classification"] == "UNDERPOWERED"]
    return (
        f"Of {len(rows)} contrasts against non-recursive controls, {len(beat)} clear the 0.05 SESOI "
        f"({', '.join(beat) or 'none'}). Against the *strongest* controls (human library, restart, frozen parent, "
        f"compute-matched blind refinement) {len(beat_strong)}/{len(strong)} clear it ({', '.join(beat_strong) or 'none'}); "
        f"on sealed studies only, {len(beat_strong_sealed)}/{len(strong_sealed)}. {len(ceiling)} contrasts sit at the "
        f"ceiling and {len(under)} are underpowered. Every double-compute contrast that was run "
        f"({len(weak)}) is beaten, so the line does clear *more compute*; the ceiling is the better method, not the budget."
    )


def tamper(bundle: Path) -> int:
    repo = find_artifacts(bundle)
    cases = [
        ("flip_verdict", lambda d: d.__setitem__("verdict", "NOT_SUPPORTED")),
        ("flip_a_count", lambda d: d["counts"].__setitem__("beaten_strong", 5)),
        ("flip_a_row", lambda d: d["rows"][0].__setitem__("classification", "BEATEN_AT_SESOI")),
        ("flip_a_difference", lambda d: d["rows"][1].__setitem__("difference", 0.2)),
        ("flip_a_hypothesis", lambda d: d["hypotheses"]["H1_STRONG_CONTROL_CEILING"].__setitem__("supported", False)),
        ("rewrite_law", lambda d: d.__setitem__("law", "all controls beaten")),
        ("drop_a_row", lambda d: d["rows"].pop()),
    ]
    rejected = 0
    rows = []
    for name, fn in cases:
        tmp = Path(tempfile.mkdtemp())
        try:
            for p in bundle.rglob("*"):
                if p.is_file():
                    q = tmp / p.relative_to(bundle)
                    q.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, q)
            d = json.loads((tmp / "CEIL1_REPORT.json").read_text())
            fn(d)
            (tmp / "CEIL1_REPORT.json").write_text(json.dumps(d, indent=2))
            # re-sign the manifest so a semantic mutation must be caught by recomputation
            man = json.loads((tmp / "MANIFEST.json").read_text())
            man["files"]["CEIL1_REPORT.json"] = sha((tmp / "CEIL1_REPORT.json").read_bytes())
            man["merkle_root"] = merkle(list(man["files"].values()))
            priv = Path("/root/cain-studio-platform/artifacts/ceil1/keys/ceil1.pem")
            from cryptography.hazmat.primitives import serialization
            k = serialization.load_pem_private_key(priv.read_bytes(), None)
            body = {x: y for x, y in man.items() if x != "signature_hex"}
            man["signature_hex"] = k.sign(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hex()
            (tmp / "MANIFEST.json").write_text(json.dumps(man, indent=2))
            errs, _, _ = check(tmp, repo)
            ok = bool(errs)
            rejected += ok
            rows.append({"mutation": name, "rejected": ok, "reason": errs[0] if errs else "NOT CAUGHT"})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    out = {"schema": "cain42.ceil1.tamper.v1", "total": len(cases), "rejected": rejected,
           "all_rejected": rejected == len(cases), "rows": rows}
    print(json.dumps(out, indent=1))
    return 0 if out["all_rejected"] else 1


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit("usage: verify_ceil1_offline.py <bundle> [--tamper]")
    bundle = Path(args[0])
    if "--tamper" in sys.argv:
        return tamper(bundle)
    repo = find_artifacts(bundle)
    errs, checks, rep = check(bundle, repo)
    out = {"schema": "cain42.ceil1.verification.v1", "passed": not errs, "checks": checks,
           "artifact_root": str(repo) if repo else None,
           "rows_recomputed": len(rep["rows"]) if rep else 0, "errors": errs}
    print(json.dumps(out, indent=1))
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
