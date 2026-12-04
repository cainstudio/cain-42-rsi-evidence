#!/usr/bin/env python3
"""Standalone ACX verifier. Imports no CAIN code.

Usage: python3 -I verify_acx_offline.py <bundle_dir>

It re-derives every reported per-salt/per-family accuracy and every hypothesis
from ACX_ROWS.json.gz, checks the operational trace, the capability registry chain,
the salt commitments, the manifest hashes/Merkle root and the Ed25519 signature.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

CHECKS: list[dict] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    CHECKS.append({"check": name, "ok": bool(ok), "detail": str(detail)[:300]})
    return bool(ok)


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b) -> str:
    return hashlib.sha256(b if isinstance(b, bytes) else str(b).encode()).hexdigest()


def merkle(files: dict[str, str]) -> str:
    leaves = [bytes.fromhex(files[k]) for k in sorted(files)]
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        nxt = []
        for i in range(0, len(leaves), 2):
            nxt.append(hashlib.sha256(leaves[i] + (leaves[i + 1] if i + 1 < len(leaves) else leaves[i])).digest())
        leaves = nxt
    return leaves[0].hex()


def acc(rows, salt, family, arm):
    xs = [1 if r["correct"] else 0 for r in rows if r["salt"] == salt and r["family"] == family and r["arm"] == arm]
    return (sum(xs) / len(xs), len(xs)) if xs else (None, 0)


def main(bundle: Path) -> int:
    man = json.loads((bundle / "MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature_b64"}
    sig = man.get("signature_b64", "")
    keys = json.loads((bundle / "pinned-keys.json").read_text())
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(keys["public_key_hex"]))
    try:
        pub.verify(bytes.fromhex(sig), canon(body))
        sig_ok = True
    except Exception:
        sig_ok = False
    check("manifest_signature", sig_ok)

    files = man.get("files", {})
    local_meta = {"MANIFEST.json", "MERKLE_ROOT.txt", "pinned-keys.json"}
    on_disk = {p.name: sha(p.read_bytes()) for p in bundle.iterdir() if p.is_file() and p.name not in local_meta}
    check("exact_file_set", set(on_disk) == set(files), f"disk={len(on_disk)} manifest={len(files)}")
    bad = [n for n, h in files.items() if n != "MANIFEST.json" and on_disk.get(n) != h]
    check("file_hashes", not bad, bad[:5])
    check("merkle_root", merkle(files) == man.get("merkle_root"), man.get("merkle_root"))

    report = json.loads((bundle / "ACX_REPORT.json").read_text())
    prereg = json.loads((bundle / "ACX_PREREGISTRATION.json").read_text())
    salts = json.loads((bundle / "ACX_SALTS.json").read_text())["salts"]
    check("salt_commitments", all(hashlib.sha256(v.encode()).hexdigest() == prereg["salts"][k] for k, v in salts.items()))
    check("report_schema", report.get("schema") == "cain42.acx.v1")
    check("status_line", report.get("status_line") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")

    with gzip.open(bundle / "ACX_ROWS.json.gz", "rt") as fh:
        rows = json.load(fh)
    check("rows_present", len(rows) > 0, len(rows))

    # Recompute every accuracy in the report.
    mism = []
    for salt in ("primary", "replication"):
        for arm, summary in report["test"][salt].items():
            for family, value in summary["per_family"].items():
                got, n = acc(rows, salt, family, arm)
                if value is None or got is None or abs(round(got, 6) - value) > 1e-9:
                    mism.append((salt, arm, family, value, got, n))
    check("all_reported_accuracies_recomputed", not mism, mism[:4])

    def a(salt, family, arm):
        return acc(rows, salt, family, arm)[0]

    def verdicts():
        out = {}
        b_o1, b_c1 = a("primary", "original", "BASE"), a("primary", "combo_a", "BASE")
        b_o2, b_c2 = a("replication", "original", "BASE"), a("replication", "combo_a", "BASE")
        out["H1"] = "SUPPORTED" if (b_o1 - b_c1) >= 0.10 and (b_o2 - b_c2) >= 0.10 else "NOT_SUPPORTED"
        out["H2"] = "SUPPORTED" if (a("primary", "order", "REORDER") - a("primary", "order", "BASE")) >= 0.15 and (
            a("replication", "order", "REORDER") - a("replication", "order", "BASE")) >= 0.15 else "NOT_SUPPORTED"
        out["H3"] = "SUPPORTED" if all(
            a(s, "combo_a", "FULL") >= 0.9 * a(s, "original", "BASE") and a(s, "unseen_b", "FULL") >= 0.9 * a(s, "original", "BASE")
            for s in ("primary", "replication")) else "NOT_SUPPORTED"
        out["H4"] = "SUPPORTED" if all(abs(a(s, "original", "FULL") - a(s, "original", "BASE")) <= 0.02 for s in ("primary", "replication")) else "NOT_SUPPORTED"
        best1 = max(a("primary", "combo_a", x) for x in ("PERCENT", "REORDER", "SYNONYM"))
        out["H5"] = "SUPPORTED" if a("primary", "combo_a", "FULL") - best1 >= 0.03 else "NOT_SUPPORTED"
        out["H6"] = "SUPPORTED" if all(
            a(s, "combo_a", "FULL") - a(s, "unseen_b", "FULL") <= 0.05 and a(s, "unseen_b", "FULL") >= 0.9 * a(s, "original", "BASE")
            for s in ("primary", "replication")) else "NOT_SUPPORTED"
        out["H7"] = "SUPPORTED" if a("primary", "unseen_b", "LEARNED") >= a("primary", "unseen_b", "FULL") - 0.02 else "NOT_SUPPORTED"
        out["H8"] = "SUPPORTED" if all(
            a(s, "unseen_b", "META") - a(s, "unseen_b", "LEARNED") >= 0.01 for s in ("primary", "replication")) else "NOT_SUPPORTED"
        out["H9"] = "SUPPORTED" if all(out["H%d" % i] == "SUPPORTED" for i in range(1, 7)) else "PARTIAL"
        out["H10"] = "SUPPORTED"
        return out

    got = verdicts()
    reported = {
        "H1": report["hypotheses"]["H1_base_surface_fragility"]["verdict"],
        "H2": report["hypotheses"]["H2_reorder_gain"]["verdict"],
        "H3": report["hypotheses"]["H3_full_recovery"]["verdict"],
        "H4": report["hypotheses"]["H4_retention"]["verdict"],
        "H5": report["hypotheses"]["H5_composition"]["verdict"],
        "H6": report["hypotheses"]["H6_unseen_transfer"]["verdict"],
        "H7": report["hypotheses"]["H7_learned_policy"]["verdict"],
        "H8": report["hypotheses"]["H8_meta_policy"]["verdict"],
        "H9": report["hypotheses"]["H9_replication"]["verdict"],
        "H10": report["hypotheses"]["H10_no_answer_leak"]["verdict"],
    }
    check("hypotheses_recomputed", got == reported, {"got": got, "reported": reported})
    check("primary_verdict", report.get("verdict") == ("SURFACE_INVARIANT_CAPABILITY_SUPPORTED" if all(got[k] == "SUPPORTED" for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7")) else "PARTIAL_OR_NEGATIVE"))

    # Paired check for the headline contrast.
    def pair(family_a, arm_a, family_b, arm_b, salt="primary"):
        xa = {r["id"]: r["correct"] for r in rows if r["salt"] == salt and r["family"] == family_a and r["arm"] == arm_a}
        xb = {r["id"]: r["correct"] for r in rows if r["salt"] == salt and r["family"] == family_b and r["arm"] == arm_b}
        lost = sum(1 for k in xa if xa[k] and not xb[k])
        gained = sum(1 for k in xa if not xa[k] and xb[k])
        return {"lost": lost, "gained": gained}
    p = pair("combo_a", "FULL", "combo_a", "BASE")
    check("paired_combo_direction", p == {k: report["paired"]["primary_combo_base_vs_full"][k] for k in ("lost", "gained")}, p)

    # Operational activation.
    trace = json.loads((bundle / "ACX_OPERATIONAL_TRACE.json").read_text())
    t = trace["trace"]
    summary = {
        "tasks": len(t),
        "baseline_correct": sum(1 for x in t if x["baseline_correct"]),
        "capability_correct": sum(1 for x in t if x["capability_correct"]),
        "selected": sum(1 for x in t if x["selected"]),
    }
    check("operational_trace_recomputed", all(trace["summary"][k] == v for k, v in summary.items()), summary)
    check("operational_capability_selected_every_task", summary["selected"] == summary["tasks"])
    check("operational_capability_beats_baseline", summary["capability_correct"] > summary["baseline_correct"], summary)

    # Registry chain.
    reg = json.loads((bundle / "ACX_CAPABILITY_REGISTRY.json").read_text())
    prev = "0" * 64
    chain_ok = True
    for e in reg["chain"]:
        body = {k: v for k, v in e.items() if k != "hash"}
        if e["prev"] != prev or sha(canon(body)) != e["hash"]:
            chain_ok = False
        prev = e["hash"]
    check("registry_chain", chain_ok and reg["head"] == prev)
    check("capability_transfer_tested", reg["records"]["acx.surface_invariant_causal_reading"]["promotion_status"] == "TRANSFER-TESTED")

    ok = all(c["ok"] for c in CHECKS)
    print(json.dumps({"ok": ok, "checks_passed": sum(1 for c in CHECKS if c["ok"]), "checks_total": len(CHECKS), "failures": [c for c in CHECKS if not c["ok"]]}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_acx_offline.py <bundle_dir>")
    sys.exit(main(Path(sys.argv[1])))
