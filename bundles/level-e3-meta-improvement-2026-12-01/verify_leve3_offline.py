#!/usr/bin/env python3
"""Standalone verifier for LEVEL-E3. Imports no CAIN code.

Recomputes the per-salt deltas and every hypothesis from the reported salt aggregates,
and verifies the signed manifest + Merkle root.
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
FAIL = []
def check(n, c, d=""):
    print(("PASS " if c else "FAIL ") + n + ((" :: " + str(d)) if d and not c else ""))
    if not c: FAIL.append(n)
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(hs):
    lv = sorted(hs)
    while len(lv) > 1:
        if len(lv) % 2: lv.append(lv[-1])
        lv = [sha((lv[i] + lv[i+1]).encode()) for i in range(0, len(lv), 2)]
    return lv[0] if lv else sha(b"")
def main():
    b = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    rep = json.loads((b / "LEVEL_E3_REPORT.json").read_text())
    pre = json.loads((b / "LEVEL_E3_PREREGISTRATION.json").read_text())
    man = json.loads((b / "MANIFEST.json").read_text())
    check("report sealed", rep.get("sealed") is True)
    check("status line", rep.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    check("zero model calls", rep.get("model_calls") == 0)
    check("external review not claimed", rep.get("external_review", "NOT_OBTAINED") == "NOT_OBTAINED")
    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    s = rep["salts"]; S = rep["design"]["salts"]
    # recompute every held-out rate, improvement and delta from the exported per-world rows
    for x in S:
        for fam in ("B", "C"):
            rows = s[x]["held"][fam]
            base = sum(r["base"] for r in rows) / len(rows)
            rates = {op: sum(r["ops"][op] for r in rows) / len(rows) for op in rep["design"]["operators"]}
            for kind in ("P0", "P1"):
                op = s[x][kind]["op"]
                want = 0.0 if op == "BASE" else rates[op] - base
                got = s[x][kind]["improvement"][fam]
                check(f"{x} {fam} {kind} improvement recomputed", abs(got - want) <= 1e-9, (got, want))
                if op != "BASE":
                    check(f"{x} {fam} {kind} rate recomputed", abs(s[x][kind]["improvement"].get("rate", {}).get(fam, want) - rates[op]) <= 1e-9)
            check(f"{x} {fam} base recomputed", abs(s[x]["base"][fam] - base) <= 1e-9, (s[x]["base"][fam], base))
    def d(x, fam): return s[x]["P1"]["improvement"][fam] - s[x]["P0"]["improvement"][fam]
    SES = rep["design"]["sesoi"]
    exp = {
      "H1_heldout_B": all(d(x, "B") >= SES for x in S),
      "H2_heldout_C": all(d(x, "C") >= SES for x in S),
      "H3_product_changed": all(s[x]["P1"]["op"] != s[x]["P0"]["op"] for x in S),
      "H4_budget_matched": all(abs(s[x]["P0"]["log"]["spent"] - 60) < 1e-9 and abs(s[x]["P1"]["log"]["spent"] - 60) < 1e-9 for x in S),
      "H5_no_regression": all(s[x]["P1"]["dev"] >= s[x]["P1"]["log"].get("base_dev", 0) - 1e-9 for x in S),
    }
    exp["H6_replicated"] = exp["H1_heldout_B"] and exp["H2_heldout_C"]
    for k, v in exp.items():
        check(f"{k} recomputed", rep["hypotheses"][k]["supported"] == v, (rep["hypotheses"][k]["supported"], v))
    ok = sum(1 for v in exp.values() if v)
    prim = exp["H1_heldout_B"] and exp["H2_heldout_C"]
    check("count", rep["hypotheses_supported"] == ok, (rep["hypotheses_supported"], ok))
    check("verdict", rep["verdict"] == ("LEVEL_E_SUPPORTED_BOUNDED" if prim else "LEVEL_E_NOT_SUPPORTED"))
    check("primary flag", rep["primary_claim_supported"] == prim)
    declared = man["files"]
    actual = [p for p in b.rglob("*") if p.is_file() and p.name not in ("MANIFEST.json","MERKLE_ROOT.txt","VERIFICATION_RESULTS.json","TAMPER_RESULTS.json")]
    check("file set", sorted(str(p.relative_to(b)) for p in actual) == sorted(declared))
    check("merkle", merkle([sha((b / r).read_bytes()) for r in declared]) == man["merkle_root"])
    check("merkle file", (b / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    check("hashes", all(sha((b / r).read_bytes()) == h for r, h in declared.items()))
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    bm = {k: v for k, v in man.items() if k != "signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]), canon(bm))
        check("manifest signature", True)
    except Exception as e:
        check("manifest signature", False, e)
    print()
    if FAIL:
        print("FAILED", len(FAIL)); return 1
    print("ALL CHECKS PASSED"); return 0
if __name__ == "__main__": raise SystemExit(main())
