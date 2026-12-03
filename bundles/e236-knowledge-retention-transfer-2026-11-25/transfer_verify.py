#!/usr/bin/env python3
"""Standalone verifier for E236 c8 tracks (B/B2 transfer, D/E lineage). Imports no CAIN code.
Usage: python3 -I transfer_verify.py <dir containing PART1 prereg + freeze + track folders>
Recomputes every pooled exact McNemar contrast, the Holm adjustment and the verdicts from raw
per-task rows; checks salt reveals against the frozen commitments, the freeze-before-run order,
the permit receipts' Ed25519 signatures and their binding to each stage result's SHA-256."""
import hashlib, json, sys
from math import comb
from pathlib import Path
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()
def mc(x, y):
    n = x + y; return {"child_only": x, "parent_only": y, "n": n, "p_one_sided": sum(comb(n, k) for k in range(x, n + 1)) / (2 ** n) if n else 1.0}
def holm(ps):
    order = sorted(ps, key=lambda k: ps[k]); m = len(order); out = {}; run = 0.0
    for i, k in enumerate(order): run = max(run, min(1.0, ps[k] * (m - i))); out[k] = run
    return out
def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else "."); checks = []
    def ck(n, ok, d=""): checks.append({"check": n, "ok": bool(ok), "detail": str(d)[:200]})
    pre_b = (B / "E236_PREREGISTRATION_PART1.json").read_bytes(); frz = json.loads((B / "E236_PREREGISTRATION_PART1_FREEZE.json").read_text())
    ck("prereg hash = freeze record", sha(pre_b) == frz["preregistration_sha256"]); pre = json.loads(pre_b)
    want_tracks = [a for a in sys.argv[2:]] or ["rsi", "transfer"]
    for track, part in [(x, x) for x in want_tracks]:
        d = B / track
        if not (d / f"E236_{track.upper()}_RUN_REPORT.json").exists(): ck(f"{track} report present", False); continue
        rep = json.loads((d / f"E236_{track.upper()}_RUN_REPORT.json").read_text()); gov = json.loads((d / f"E236_{track.upper()}_GOVERNANCE.json").read_text())
        sr = json.loads((d / f"E236_{track.upper()}_SALTS_REVEALED.json").read_text())["salts"]
        commits = pre["parts"][part]["content"]["salt_commitments_sha256"]
        pp = B / "PREREG_PARTS" / f"{part}.json"
        ck(f"{track} part file hash = freeze", pp.exists() and sha(pp.read_bytes()) == frz["parts_sha256"][part] == pre["parts"][part]["sha256"])
        ck(f"{track} part content = prereg", pp.exists() and json.loads(pp.read_text()) == pre["parts"][part]["content"])
        ck(f"{track} salts match commitments", set(sr) == set(commits) and all(sha(bytes.fromhex(sr[k])) == commits[k] for k in commits))
        ck(f"{track} frozen before run", frz["frozen_at"] <= rep["generated_at"] and rep["freeze"]["preregistration_sha256"] == frz["preregistration_sha256"])
        ck(f"{track} status", rep["status"] == STATUS)
        res = rep["results"]; H = rep["hypotheses"]
        def pool(fa, fb, keep=None):
            x = y = 0
            for r in res:
                A, Bs = set(fa(r)), set(fb(r))
                if keep: k = set(keep(r)); A &= k; Bs &= k
                x += len(A - Bs); y += len(Bs - A)
            return mc(x, y)
        if track == "transfer":
            arm = lambda a: (lambda r: r["arms"][a]["solved"])
            C = {"H-B1": pool(arm("aligned_v2"), arm("identity")), "H-B2": pool(arm("aligned_v2"), arm("random_mapping")), "H-B3": pool(arm("aligned_v2"), arm("compute")),
                 "H-B5": pool(arm("target_learner"), arm("scratch"), lambda r: r["only_idx"]), "H-B6": pool(arm("transfer_plus_learner"), arm("target_learner"))}
            ck("transfer 3 salts x 40 tasks", len(res) == 3 and all(len(r["shared_idx"]) == 20 and len(r["only_idx"]) == 20 for r in res))
            ck("transfer leakage 0", all(r["leakage_audit"]["dev_programs_in_sealed"] == 0 for r in res))
            b4 = sum(1 for r in res if not r["abstain"] and r["coverage"]["v2_functional"] == r["coverage"]["shared_chunks"])
            ck("H-B4 recomputed", H["H-B4"]["verdict"] == ("SUPPORTED" if b4 == 3 else "NOT_SUPPORTED"))
        else:
            C = {"H-D1": pool(lambda r: r["archive"]["final"], lambda r: r["greedy"]["final"]), "H-D2": pool(lambda r: r["archive"]["final"], lambda r: r["controls"]["depth4_primitives"]),
                 "H-E1": pool(lambda r: r["greedy"]["final"], lambda r: r["greedy"]["g4"]), "H-E2": pool(lambda r: r["archive"]["final"], lambda r: r["archive"]["g4"])}
            ck("rsi 18 family-salts x 48 sealed", len(res) == 18 and all(r["sealed"] == 48 for r in res))
            ck("rsi solved sets within sealed uids", all(set(r["greedy"]["final"]) | set(r["archive"]["final"]) <= set(r["sealed_uids"]) for r in res))
        hp = holm({k: v["p_one_sided"] for k, v in C.items()})
        for k, v in C.items():
            ck(f"{k} contrast recomputed", H[k]["contrast"] == v, (H[k]["contrast"], v))
            ck(f"{k} Holm + verdict recomputed", abs(H[k]["holm_p"] - hp[k]) < 1e-12 and H[k]["verdict"] == ("SUPPORTED" if v["child_only"] > v["parent_only"] and hp[k] < 0.05 else "NOT_SUPPORTED"))
        ok = {k: H[k]["verdict"] == "SUPPORTED" for k in C}
        want = ({"TRANSFER_SUPPORTED": ok["H-B1"] and ok["H-B2"] and ok["H-B3"], "TARGET_LEARNING_SUPPORTED": ok["H-B5"], "CONTENT_ADDS_TO_LEARNING": ok["H-B6"]} if track == "transfer"
                else {"ARCHIVE_BEATS_GREEDY": ok["H-D1"], "IMPROVEMENT_CONTINUES": ok["H-E1"] or ok["H-E2"]})
        ck(f"{track} verdict recomputed", rep["verdict"] == want, (rep["verdict"], want))
        t = gov["tests"]; ck(f"{track} governance 9/9", len(t) == 9 and t[0]["refused"] is False and all(x["refused"] for x in t[1:]))
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(gov["permit_public_key"]))
            for s in gov["stages"]: rc = s["receipt"]; pk.verify(bytes.fromhex(rc["signature"]), canon({k: v for k, v in rc.items() if k != "signature"}))
            ck(f"{track} receipt signatures", True)
        except Exception as ex: ck(f"{track} receipt signatures", False, ex)
        ck(f"{track} receipts bind results", len(gov["stages"]) == len(res) and all(s["receipt"]["result_sha256"] == sha(canon(r)) for s, r in zip(gov["stages"], res)))
    ok = all(c["ok"] for c in checks)
    print(json.dumps({"checks": len(checks), "passed": sum(c["ok"] for c in checks), "ok": ok, "verification": "E236 c8 tracks B/B2/D/E"}))
    for c in checks:
        if not c["ok"]: print("FAIL", c["check"], c["detail"])
    return 0 if ok else 1
if __name__ == "__main__": sys.exit(main())
