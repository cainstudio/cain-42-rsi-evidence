#!/usr/bin/env python3
"""E448-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, math, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SALTS = ("primary", "replication")
ARMS = ("majority", "agree2", "single_a", "single_b", "single_c", "pair_ac", "pair_bc")
N = 96


def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def load(p): return json.loads(Path(p).read_text())


class C:
    def __init__(self): self.r = []
    def add(self, n, ok, d=""): self.r.append({"check": n, "ok": bool(ok), "detail": d})
    def finish(self):
        ok = sum(1 for x in self.r if x["ok"]); n = len(self.r)
        for x in self.r: print(f'{"PASS" if x["ok"] else "FAIL"}  {x["check"]}  {x["detail"]}')
        print(f"\n{ok}/{n} checks passed · {STATUS}")
        return 0 if ok == n else 1


def mcnemar(a, b):
    n01 = sum(1 for x, y in zip(a, b) if not x and y)
    n10 = sum(1 for x, y in zip(a, b) if x and not y)
    n = n01 + n10
    if n == 0: return 1.0, n01, n10
    def cdf(k): return sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    p = 2 * min(cdf(min(n01, n10)), 1 - cdf(max(n01, n10) - 1))
    return round(min(1.0, p), 6), n01, n10


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E448-M_SIGNED_BODY.json")
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man.get("signature", "")), canon(body))
        ch.add("manifest_signature", True, man["pubkey_fingerprint"])
    except Exception as e: ch.add("manifest_signature", False, repr(e)[:80])
    decl = man.get("files", {}); bad = [n for n, hh in decl.items() if not (B / n).exists() or sha((B / n).read_bytes()) != hh]
    ch.add("file_hashes", not bad, f"{len(decl)} files" + (f", bad={bad[:3]}" if bad else ""))
    lv = sorted(decl.values())
    while len(lv) > 1:
        if len(lv) % 2: lv.append(lv[-1])
        lv = [sha((lv[i] + lv[i + 1]).encode()) for i in range(0, len(lv), 2)]
    ch.add("merkle_root", (lv[0] if lv else sha(b"")) == man.get("merkle_root"), str(man.get("merkle_root"))[:16])
    pre = load(B / "E448-M_PREREGISTRATION.json"); frz = load(B / "E448-M_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E448-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    sal = load(B / "E448-M_SALT_REVEALED.json")["salts"]
    ch.add("salt_commitments", all(sha(bytes.fromhex(sal[k])) == pre["salt_commitment_sha256"][k] for k in SALTS), ", ".join(SALTS))
    rep = load(B / "E448-M_RUN_REPORT.json")
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    ok = True; det = []
    for s in SALTS:
        per = rep["results"][s]["per_world"]
        acc = {a: round(sum(1 for x in per[a] if x) / N, 6) for a in ARMS}
        for a in ARMS:
            if abs(acc[a] - rep["results"][s]["acc"][a]) > 1e-9: ok = False; det.append(f"{s}|{a}")
        order = sorted(ARMS, key=lambda a: (-acc[a], a)); best, second = order[0], order[1]
        if best != rep["results"][s]["best"] or second != rep["results"][s]["second"]: ok = False; det.append(f"{s}|order")
        p, n01, n10 = mcnemar(per[second], per[best])
        if abs(p - rep["results"][s]["mcnemar_best_second"]) > 1e-9: ok = False; det.append(f"{s}|p")
        cov = round(sum(1 for i in range(N) if any(per[a][i] for a in ARMS)) / N, 6)
        if abs(cov - rep["results"][s]["coverage"]) > 1e-9: ok = False; det.append(f"{s}|cov")
    ch.add("recompute_gap", ok, f"{len(det)} mismatches")
    def blk(s):
        r = rep["results"][s]
        return {"H1": r["gap"] >= 0.05 and r["mcnemar_best_second"] < 0.05,
                "H2": r["best"] == rep["results"]["primary"]["best"],
                "H3": r["coverage"] >= r["acc"][r["best"]] + 0.10,
                "H4": r["gap_majority"] >= 0.05 and r["mcnemar_best_majority"] < 0.05}
    p, r = blk("primary"), blk("replication")
    for k in ("H1", "H2", "H3", "H4"):
        ch.add(f"recompute:{k}", p[k] == (rep["hypotheses"][k]["verdict"] == "SUPPORTED"), f'primary={"PASS" if p[k] else "FAIL"}')
    h5 = all(r[k] for k in ("H1", "H2", "H3", "H4"))
    ch.add("recompute:H5", h5 == (rep["hypotheses"]["H5"]["verdict"] == "SUPPORTED"), f'replication={"PASS" if h5 else "FAIL"}')
    ch.add("external_review_blocked", rep["hypotheses"]["H6"]["verdict"] == "BLOCKED", rep["hypotheses"]["H6"]["verdict"])
    passed = sum(1 for k in ("H1", "H3", "H4") if p[k])
    exp = ("PROCEDURE_GAP_SUPPORTED" if passed == 3 and h5 else "PARTIAL" if passed >= 2 else "NOT_SUPPORTED")
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
