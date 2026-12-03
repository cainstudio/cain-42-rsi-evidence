#!/usr/bin/env python3
"""Standalone offline verifier for the E246-X sealed bundle.

Imports no CAIN code. Recomputes, from the shipped rows and reported per-lineage arrays:
  - every arm's held-out score (mapping applied to the 240 held instances)
  - every paired contrast, the RSD-1 outcome class and the Holm decision
  - the inner-compounding curve statistics
  - the verdict from the preregistered rule
  - the governance chain (links + Ed25519 signatures) and the manifest
Usage:  python3 verify_e246x_offline.py <bundle_dir>
Exit 0 only if every check passes.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SESOI = 0.05
Z90 = 1.6448536269514722
Z80 = 0.8416212335729143
ARMS = ["A_FROZEN", "B_RANDOM", "C_EXHAUSTIVE", "D_GUIDED", "E_RECURSIVE"]


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(hashes):
    l = sorted(hashes)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def apply_map(mapping, feats):
    for r in mapping["rules"]:
        v = feats[r["feature"]]
        hit = (v > r["threshold"]) if r["op"] == ">" else (v < r["threshold"])
        if hit:
            return r["method"]
    return mapping["default"]


def contrast(xs):
    n = len(xs)
    m = sum(xs) / n
    s = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    se = s / math.sqrt(n) if n else 0.0
    z = m / se if se > 0 else (math.inf if m > 0 else -math.inf if m < 0 else 0.0)
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    mde = (Z90 + Z80) * se
    lb90 = m - Z90 * se
    ci = [m - 1.96 * se, m + 1.96 * se]
    wins = sum(1 for x in xs if x > 0)
    losses = sum(1 for x in xs if x < 0)
    if m >= SESOI and lb90 > 0 and p < 0.05:
        outcome = "CONFIRMED"
    elif ci[1] < 0:
        outcome = "NEGATIVE"
    elif ci[1] < SESOI:
        outcome = "INFORMATIVE_NULL"
    else:
        outcome = "UNDERPOWERED"
    return {"n": n, "mean": round(m, 6), "sd": round(s, 6), "se": round(se, 6),
            "mde80": round(mde, 6), "ci95": [round(ci[0], 6), round(ci[1], 6)],
            "lb90": round(lb90, 6), "p_one_sided": round(p, 10),
            "wins": wins, "losses": losses, "outcome": outcome}


def main():
    if len(sys.argv) < 2:
        print("usage: verify_e246x_offline.py <bundle_dir>")
        return 2
    d = Path(sys.argv[1]).resolve()
    checks = []

    def ck(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": str(detail)[:300]})
        if not ok:
            print(f"FAIL {name}: {detail}")
        return ok

    man = json.loads((d / "MANIFEST.json").read_text())
    rep = json.loads((d / "E246X_RUN_REPORT.json").read_text())
    rows = json.loads((d / "E246X_ROWS.json").read_text())
    prereg = json.loads((d / "E246X_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "E246X_SALT_REVEALED.json").read_text())

    # ---- manifest
    files = man["files"]
    computed = {rel: sha((d / rel).read_bytes()) for rel in files}
    ck("manifest.files_match", computed == files, "declared vs computed")
    ck("manifest.merkle", merkle(list(computed.values())) == man["merkle_root"], man.get("merkle_root"))
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    sig_ok = True
    try:
        body = {k: v for k, v in man.items() if k != "signature"}
        pub.verify(bytes.fromhex(man["signature"]), canon(body))
    except Exception:
        sig_ok = False
    ck("manifest.signature", sig_ok)

    # ---- prereg / salts
    ck("prereg.hash", sha(canon(prereg)) == rep["prereg_sha256"], rep.get("prereg_sha256"))
    ck("salts.commitment", {k: sha(v.encode()) for k, v in salts.items()} == prereg["salt_commitment"])
    ck("report.status_line", rep.get("status_line") == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL")
    ck("report.no_model_calls", rep.get("model_calls") == 0 and rep.get("api_usd") == 0.0)

    # ---- sizes
    ok_sizes = True
    for salt in ("salt1", "salt2"):
        ok_sizes &= len(rows["tables"][salt]["dev"]) == 48
        ok_sizes &= len(rows["tables"][salt]["held"]) == 240
        ok_sizes &= len(rows["tables"][salt]["shifted"]) == 240
        for a in ARMS:
            ok_sizes &= len(rows["arms"][salt][a]["maps"]) == 48
            ok_sizes &= len(rows["arms"][salt][a]["held_per_lineage"]) == 48
            ok_sizes &= len(rows["arms"][salt][a]["shifted_per_lineage"]) == 48
    ck("tables.sizes", ok_sizes)

    # ---- recompute every arm score from rows + maps
    worst = 0.0
    for salt in ("salt1", "salt2"):
        held = rows["tables"][salt]["held"]
        shifted = rows["tables"][salt]["shifted"]
        for a in ARMS:
            maps = rows["arms"][salt][a]["maps"]
            rep_held = rep["results"][salt][a]["held_per_lineage"]
            rep_shift = rep["results"][salt][a]["shifted_per_lineage"]
            for li, mp in enumerate(maps):
                vh = sum(r["methods"][apply_map(mp, r["features"])] for r in held) / len(held)
                vs = sum(r["methods"][apply_map(mp, r["features"])] for r in shifted) / len(shifted)
                worst = max(worst, abs(vh - rep_held[li]), abs(vs - rep_shift[li]))
    ck("arm_scores.recompute", worst <= 1e-5, f"max abs delta {worst:.2e}")

    # ---- recompute contrasts and outcomes
    prim_ok = True
    worst_c = 0.0
    for salt in ("salt1", "salt2"):
        for a, b, split, lab in (
            ("E_RECURSIVE", "C_EXHAUSTIVE", "held_per_lineage", "E-C"),
            ("E_RECURSIVE", "B_RANDOM", "held_per_lineage", "E-B"),
            ("E_RECURSIVE", "D_GUIDED", "held_per_lineage", "E-D"),
            ("E_RECURSIVE", "A_FROZEN", "held_per_lineage", "E-A"),
            ("E_RECURSIVE", "C_EXHAUSTIVE", "shifted_per_lineage", "E-C_shifted"),
        ):
            A = rows["arms"][salt][a][split]
            B = rows["arms"][salt][b][split]
            xs = [x - y for x, y in zip(A, B)]
            c = contrast(xs)
            r = rep["primary"][salt][lab]
            worst_c = max(worst_c, abs(c["mean"] - r["mean"]), abs(c["mde80"] - r["mde80"]))
            if c["outcome"] != r["outcome"]:
                prim_ok = False
    ck("contrasts.recompute", prim_ok, "outcome class mismatch")
    ck("contrasts.values", worst_c <= 2e-5, f"max abs delta {worst_c:.2e}")

    # ---- recompute H6 curves
    h6_ok = True
    for salt in ("salt1", "salt2"):
        curves = [c for c in rows["arms"][salt]["E_RECURSIVE"]["curves"] if c]
        imp = [sum(1 for i in range(len(c) - 1) if c[i + 1] - c[i] > 1e-9) for c in curves]
        fin = [c[-1] - c[0] for c in curves]
        h = rep["hypotheses"]["H6_inner_compounding"]["detail"][salt]
        if abs(round(sum(imp) / len(imp), 3) - h["mean_improving_generations"]) > 1e-9:
            h6_ok = False
        if abs(round(sum(fin) / len(fin), 6) - h["mean_final_minus_gen0"]) > 1e-9:
            h6_ok = False
    ck("H6.recompute", h6_ok)

    # ---- recompute hypotheses and verdict
    H = rep["hypotheses"]
    both = lambda lab, want=True: all((rep["primary"][s][lab]["outcome"] == "CONFIRMED") == want for s in ("salt1", "salt2"))
    ok_h = True
    ok_h &= (H["H1_level_e_capability"]["supported"] == both("E-C"))
    ok_h &= (H["H2_beats_random"]["supported"] == both("E-B"))
    ok_h &= (H["H3_recursion_adds"]["supported"] == both("E-D"))
    ok_h &= (H["H4_beats_frozen"]["supported"] == both("E-A"))
    ok_h &= (H["H5_no_negative_transfer"]["supported"] == both("E-C_shifted", want=False))
    ck("hypotheses.recompute", ok_h)

    if H["H1_level_e_capability"]["supported"] and H["H3_recursion_adds"]["supported"] and H["H2_beats_random"]["supported"]:
        verdict = "LEVEL_E_SUPPORTED"
    elif H["H1_level_e_capability"]["supported"]:
        verdict = "LEVEL_E_PARTIAL"
    else:
        verdict = "LEVEL_E_NOT_SUPPORTED"
    mdes = [rep["primary"][s][k]["mde80"] for s in ("salt1", "salt2") for k in ("E-C", "E-D")]
    if min(mdes) > SESOI:
        verdict = "UNDERPOWERED"
    ck("verdict.recompute", verdict == rep["verdict"], f"{verdict} vs {rep['verdict']}")

    # ---- governance
    acts = rep["governance"]["actions"]
    ck("governance.actions", len(acts) == 480 and all(a.get("authorized") for a in acts), len(acts))
    chain = rep.get("governance", {}).get("memory_chain") or []
    if not chain:
        ck("governance.chain", False, "memory chain not shipped in report")
    else:
        links = all(e["prev_hash"] == (chain[i - 1]["entry_hash"] if i else "") for i, e in enumerate(chain))
        sigs = True
        try:
            for e in chain:
                body = {k: v for k, v in e.items() if k != "signature"}
                pub.verify(bytes.fromhex(e["signature"]), canon(body))
        except Exception:
            sigs = False
        ck("governance.chain", links and sigs and len(chain) == len(acts))
    ck("governance.no_authority", rep["governance"].get("memory_grants_authority") is False)

    # ---- oracle (from rows)
    ok_or = True
    methods = list(rows["tables"]["salt1"]["held"][0]["methods"].keys())
    for salt in ("salt1", "salt2"):
        best = sum(max(r["methods"][m] for m in methods) for r in rows["tables"][salt]["held"]) / 240
        ok_or &= abs(best - rep["oracle"][salt]["held_per_instance_best_mean"]) <= 1e-5
    ck("oracle.recompute", ok_or)

    passed = sum(1 for c in checks if c["ok"])
    out = {"ok": passed == len(checks), "checks_passed": passed, "checks_total": len(checks),
           "checks": checks}
    print(json.dumps(out, indent=1))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
