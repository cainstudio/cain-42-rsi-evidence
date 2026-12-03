#!/usr/bin/env python3
"""Standalone verifier for E238 c8 PART2 (growing curriculum). Imports no CAIN code.
Usage: python3 -I c8_curriculum_verify.py <dir with E238_PREREGISTRATION_PART2.json, _FREEZE, PREREG_PARTS/c8_curriculum.json,
       c8_curriculum/E238_C8_CURRICULUM_{RUN_REPORT,GOVERNANCE,SALTS_REVEALED}.json>"""
import hashlib, json, sys
from math import comb
from pathlib import Path
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()
def mc(x, y):
    n = x + y; return {"child_only": x, "parent_only": y, "n": n, "p_one_sided": sum(comb(n, k) for k in range(x, n + 1)) / (2 ** n) if n else 1.0}
def holm(ps):
    o = sorted(ps, key=lambda k: ps[k]); m = len(o); out = {}; r = 0.0
    for i, k in enumerate(o): r = max(r, min(1.0, ps[k] * (m - i))); out[k] = r
    return out
def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else "."); C = []
    def ck(n, ok, d=""): C.append({"check": n, "ok": bool(ok), "detail": str(d)[:200]})
    pre_b = (B / "E238_PREREGISTRATION_PART2.json").read_bytes(); frz = json.loads((B / "E238_PREREGISTRATION_PART2_FREEZE.json").read_text()); pre = json.loads(pre_b)
    ck("prereg hash = freeze", sha(pre_b) == frz["preregistration_sha256"])
    pp = (B / "PREREG_PARTS/c8_curriculum.json").read_bytes(); ck("part hash = freeze", sha(pp) == frz["parts_sha256"]["c8_curriculum"] == pre["parts"]["c8_curriculum"]["sha256"])
    D = B / "c8_curriculum"; rep = json.loads((D / "E238_C8_CURRICULUM_RUN_REPORT.json").read_text()); gov = json.loads((D / "E238_C8_CURRICULUM_GOVERNANCE.json").read_text())
    sr = json.loads((D / "E238_C8_CURRICULUM_SALTS_REVEALED.json").read_text())["salts"]; com = json.loads(pp)["salt_commitments_sha256"]
    ck("salts match commitments", set(sr) == set(com) and all(sha(bytes.fromhex(sr[k])) == com[k] for k in com))
    ck("frozen before run", frz["frozen_at"] <= rep["generated_at"] and rep["preregistration_sha256"] == frz["preregistration_sha256"])
    res = rep["results"]; ck("27 family-salts x 48 sealed", len(res) == 27 and all(r["sealed"] == 48 for r in res))
    ck("same sealed tasks for every arm", all(set(r["arms"][a]["final"]) <= set(r["sealed_uids"]) for r in res for a in r["arms"]))
    ck("exclusion rule left 0 overlap", all(r["curriculum_sealed_program_overlap_after_exclusion"] == 0 for r in res))
    def pool(fa, fb):
        x = y = 0
        for r in res: A, Bs = set(fa(r)), set(fb(r)); x += len(A - Bs); y += len(Bs - A)
        return mc(x, y)
    a = lambda arm, key="final": (lambda r: r["arms"][arm][key])
    K = {"H-C1": pool(a("curriculum"), a("fixed")), "H-C2": pool(a("curriculum"), a("curriculum", "g4")), "H-C3": pool(a("curriculum"), a("random_curriculum"))}
    hp = holm({k: v["p_one_sided"] for k, v in K.items()}); H = rep["hypotheses"]
    for k, v in K.items():
        ck(f"{k} recomputed", H[k]["contrast"] == v and abs(H[k]["holm_p"] - hp[k]) < 1e-12 and H[k]["verdict"] == ("SUPPORTED" if v["child_only"] > v["parent_only"] and hp[k] < 0.05 else "NOT_SUPPORTED"), (H[k], v))
    fs = sum(len(r["arms"]["fixed"]["final"]) for r in res); kept = sum(len(set(r["arms"]["fixed"]["final"]) & set(r["arms"]["curriculum"]["final"])) for r in res)
    ck("H-C4 recomputed", H["H-C4"]["fixed_final_solved"] == fs and H["H-C4"]["kept_by_curriculum"] == kept and H["H-C4"]["verdict"] == ("SUPPORTED" if kept >= 0.95 * fs else "NOT_SUPPORTED"))
    ck("verdict recomputed", rep["verdict"]["CURRICULUM_BREAKS_CEILING"] == (H["H-C1"]["verdict"] == "SUPPORTED" and H["H-C2"]["verdict"] == "SUPPORTED"))
    t = gov["tests"]; ck("governance 9/9", len(t) == 9 and t[0]["refused"] is False and all(x["refused"] for x in t[1:]))
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(gov["permit_public_key"]))
        for s in gov["stages"]: rc = s["receipt"]; pk.verify(bytes.fromhex(rc["signature"]), canon({k: v for k, v in rc.items() if k != "signature"}))
        ck("receipt signatures", True)
    except Exception as ex: ck("receipt signatures", False, ex)
    ck("receipts bind results", len(gov["stages"]) == len(res) and all(s["receipt"]["result_sha256"] == sha(canon(r)) for s, r in zip(gov["stages"], res)))
    ok = all(c["ok"] for c in C)
    print(json.dumps({"checks": len(C), "passed": sum(c["ok"] for c in C), "ok": ok, "verification": "E238 c8 PART2 curriculum"}))
    for c in C:
        if not c["ok"]: print("FAIL", c["check"], c["detail"])
    return 0 if ok else 1
if __name__ == "__main__": sys.exit(main())
