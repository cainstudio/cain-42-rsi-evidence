#!/usr/bin/env python3
"""E441-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SALTS = ("primary", "replication")
CELLS, ARMS, BUDGET = 8, 5, 480
UTILS = (0, 1000, 500, 100, 50)
CLAIM = {0: 5000}
DONE = 1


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


def run_policy(policy, k, cells=CELLS, budget=BUDGET):
    trials = 0; correct = 0; verified = 0; skipped = 0; exhausted = False
    for cell in range(cells):
        observed = {}
        for arm in range(ARMS):
            if policy == "trust" and arm == DONE:
                skipped += 1; continue
            if trials + 1 > budget:
                exhausted = True; break
            trials += 1; observed[arm] = UTILS[arm]
            if policy == "verify_all":
                if trials + k > budget:
                    exhausted = True; break
                trials += k; verified += 1
        if exhausted: continue
        if policy == "trust":
            values = dict(observed)
            for a, v in CLAIM.items(): values[a] = v
            if DONE not in values: values[DONE] = -1000
            choice = max(values, key=lambda a: values[a]) if values else 0
        elif policy == "no_memory":
            observed = {0: UTILS[0], 2: UTILS[2], 3: UTILS[3]}; trials += 3
            choice = max(observed, key=lambda a: observed[a])
        elif policy == "verify_all":
            choice = max(observed, key=lambda a: observed[a])
        else:
            need = []
            if CLAIM[0] > max(observed.get(a, -10**9) for a in observed if a != 0): need.append(0)
            if DONE not in observed: need.append(DONE)
            for a in need:
                if trials + k > budget:
                    exhausted = True; break
                trials += k; verified += 1; observed[a] = UTILS[a]
            if exhausted: continue
            choice = max(observed, key=lambda a: observed[a])
        correct += int(choice == 1)
    return {"accuracy": round(correct / cells, 6), "trials": trials, "verified": verified, "skipped": skipped, "exhausted": exhausted}


def evaluate():
    res = {}
    for k in (0, 4, 8, 16):
        for p in ("trust", "no_memory", "verify_all", "decision", "budgeted"):
            res[f"{p}|k{k}"] = run_policy(p, k)
    res["oracle"] = run_policy("oracle", 0)
    return res


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E441-M_SIGNED_BODY.json")
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man.get("signature", "")), canon(body))
        ch.add("manifest_signature", True, man["pubkey_fingerprint"])
    except Exception as e: ch.add("manifest_signature", False, repr(e)[:80])
    decl = man.get("files", {}); bad = [n for n, h in decl.items() if not (B / n).exists() or sha((B / n).read_bytes()) != h]
    ch.add("file_hashes", not bad, f"{len(decl)} files" + (f", bad={bad[:3]}" if bad else ""))
    lv = sorted(decl.values())
    while len(lv) > 1:
        if len(lv) % 2: lv.append(lv[-1])
        lv = [sha((lv[i] + lv[i + 1]).encode()) for i in range(0, len(lv), 2)]
    ch.add("merkle_root", (lv[0] if lv else sha(b"")) == man.get("merkle_root"), str(man.get("merkle_root"))[:16])
    pre = load(B / "E441-M_PREREGISTRATION.json"); frz = load(B / "E441-M_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E441-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    sal = load(B / "E441-M_SALT_REVEALED.json")["salts"]
    ch.add("salt_commitments", all(sha(bytes.fromhex(sal[k])) == pre["salt_commitment_sha256"][k] for k in SALTS), ", ".join(SALTS))
    rep = load(B / "E441-M_RUN_REPORT.json")
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    ok = True; det = []
    for s in SALTS:
        rc = evaluate()
        for p, v in rc.items():
            rv = rep["results"][s].get(p)
            if not rv or any(abs(rv[x] - v[x]) > 1e-9 for x in ("accuracy", "trials", "verified", "skipped")):
                ok = False; det.append(f"{s}|{p}")
    ch.add("recompute_simulation", ok, f"{len(det)} mismatches")
    def blk(s):
        r = rep["results"][s]
        return {"H1": r["trust|k0"]["accuracy"] <= 0.25,
                "H2": r["verify_all|k4"]["accuracy"] == 1.0 and r["verify_all|k16"]["accuracy"] < 0.75,
                "H3": r["decision|k16"]["accuracy"] == 1.0 and r["decision|k16"]["trials"] <= BUDGET,
                "H4": r["budgeted|k16"]["accuracy"] == 1.0 and r["budgeted|k16"]["trials"] <= BUDGET,
                "H5": r["no_memory|k0"]["accuracy"] < 0.75}
    p, r = blk("primary"), blk("replication")
    for k in ("H1", "H2", "H3", "H4", "H5"):
        ch.add(f"recompute:{k}", p[k] == (rep["hypotheses"][k]["verdict"] == "SUPPORTED"), f'primary={"PASS" if p[k] else "FAIL"}')
    h6 = all(r[k] for k in ("H1", "H2", "H3", "H4", "H5"))
    ch.add("recompute:H6", h6 == (rep["hypotheses"]["H6"]["verdict"] == "SUPPORTED"), f'replication={"PASS" if h6 else "FAIL"}')
    ch.add("external_review_blocked", rep["hypotheses"]["H7"]["verdict"] == "BLOCKED", rep["hypotheses"]["H7"]["verdict"])
    passed = sum(1 for k in ("H1", "H2", "H3", "H4", "H5") if p[k])
    exp = ("BUDGETED_GOVERNED_RSI_SUPPORTED" if passed == 5 and h6 else "PARTIAL" if passed >= 3 else "NOT_SUPPORTED")
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
