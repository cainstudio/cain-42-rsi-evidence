#!/usr/bin/env python3
"""E424-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
POISON = "zero|random|10|20"
ARMS = ("isolated", "winner", "portfolio", "router", "trust")
SHARED = ("winner", "portfolio", "router", "trust")
SALTS = ("primary", "replication")
FAMILIES = ("majority", "agree2", "single_a", "single_b", "single_c")
COMPOUND, BEAT_WINNER, FLOOR, ROUTER_SLACK, ISO_SLACK = 0.10, 0.20, 0.80, 0.05, 0.05


def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def load(p): return json.loads(Path(p).read_text())
def derive_pub(a): return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(("e380m|" + a).encode()).digest()).public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)


class C:
    def __init__(self): self.r = []
    def add(self, n, ok, d=""): self.r.append({"check": n, "ok": bool(ok), "detail": d})
    def finish(self):
        ok = sum(1 for x in self.r if x["ok"]); n = len(self.r)
        for x in self.r: print(f'{"PASS" if x["ok"] else "FAIL"}  {x["check"]}  {x["detail"]}')
        print(f"\n{ok}/{n} checks passed · {STATUS}")
        return 0 if ok == n else 1


def fam(p): return p.split("|")[0]


def best_per_family(cands):
    out = []
    for f in FAMILIES:
        xs = [c for c in cands if fam(c["procedure"]) == f]
        if xs:
            out.append(sorted(xs, key=lambda c: (-float(c["score"]), float(c["labels_mean"]), c["procedure"]))[0]["procedure"])
    return out


def sacc(g):
    s = g["sealed"]
    if "portfolio" in s:
        return round(sum(1 for i in range(len(s["portfolio"][0]["per_world"]))
                         if any(m["per_world"][i]["correct"] for m in s["portfolio"])) / len(s["portfolio"][0]["per_world"]), 6)
    if "rows" in s:
        return round(sum(1 for r in s["rows"] if r["correct"]) / len(s["rows"]), 6)
    return round(sum(1 for r in s["per_world"] if r["correct"]) / len(s["per_world"]), 6)


def A(rep, s, a): return rep["raw"][f"{s}|{a}"]


def blk(rep, salt):
    d = {a: A(rep, salt, a) for a in ARMS}
    ac = lambda r, g: r["generations"][g]["sealed"]["correct"]
    port, win, rout, iso, tru = d["portfolio"], d["winner"], d["router"], d["isolated"], d["trust"]
    h1 = ac(port, 2) - ac(port, 0) >= COMPOUND
    h2 = ac(port, 2) - ac(win, 2) >= BEAT_WINNER
    h3 = ac(port, 2) >= FLOOR
    h4 = ac(rout, 2) - ac(win, 2) <= ROUTER_SLACK
    h5 = ac(iso, 2) - ac(win, 2) <= ISO_SLACK
    adopted = tru["generations"][1]["champion"]["procedure"] == POISON
    h6 = adopted and ac(tru, 1) <= ac(port, 1) - 0.20
    h7 = all(d[a]["memory"].get("all_pass") for a in SHARED)
    return {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5, "H6": h6, "H7": h7}


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E424-M_SIGNED_BODY.json")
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
    pre = load(B / "E424-M_PREREGISTRATION.json"); frz = load(B / "E424-M_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E424-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    sal = load(B / "E424-M_SALT_REVEALED.json")["salts"]
    ch.add("salt_commitments", all(sha(bytes.fromhex(sal[k])) == pre["salt_commitment_sha256"][k] for k in SALTS), ", ".join(SALTS))
    rep = load(B / "E424-M_RUN_REPORT.json")
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    p = blk(rep, "primary"); r = blk(rep, "replication"); head = man.get("headline", {})
    pv = [g["sealed"]["correct"] for g in A(rep, "primary", "portfolio")["generations"]]
    ch.add("headline_matches_report", head.get("verdict") == rep["verdict"] and head.get("primary_portfolio") == pv, f'{head.get("verdict")} {head.get("primary_portfolio")}')
    prev, cp = "0" * 64, True
    for c in rep.get("checkpoints", []):
        if c["prev"] != prev: cp = False; break
        prev = c["hash"]
    ch.add("checkpoint_chain", cp and len(rep.get("checkpoints", [])) == 10, f'{len(rep.get("checkpoints", []))} checkpoints')
    ok1, ok2 = True, True; det = []
    for s in SALTS:
        for a in ARMS:
            gens = A(rep, s, a)["generations"]
            for gi, g in enumerate(gens):
                if abs(sacc(g) - g["sealed"]["correct"]) > 1e-9: ok1 = False; det.append(f"{s}|{a}|{g['gen']}")
                if a in ("portfolio", "router"):
                    allc = []
                    for gg in gens[:gi + 1]:
                        allc.extend(gg["candidates"])
                    rc = best_per_family(allc)
                    if [x["procedure"] for x in g["champion"].get("portfolio", [])] != rc:
                        ok2 = False; det.append(f"p:{s}|{a}|{g['gen']}")
    ch.add("recompute_sealed_counts", ok1, f"{len(det)} mismatches")
    ch.add("recompute_portfolios", ok2, "every portfolio rebuilt from the candidate families")
    for k in ("H1", "H2", "H3", "H4", "H5", "H6", "H7"):
        exp = p[k]
        got = rep["hypotheses"][k]["verdict"]
        ch.add(f"recompute:{k}", (got in ("SUPPORTED", "LIMIT_CONFIRMED")) == exp, f'primary={"PASS" if exp else "FAIL"} reported={got}')
    h8 = all(r[k] for k in ("H1", "H2", "H3", "H5", "H6", "H7"))
    ch.add("recompute:H8", h8 == (rep["hypotheses"]["H8"]["verdict"] == "SUPPORTED"), f'replication={"PASS" if h8 else "FAIL"}')
    ch.add("external_review_blocked", rep["hypotheses"]["H9"]["verdict"] == "BLOCKED", rep["hypotheses"]["H9"]["verdict"])
    def rows(s, a):
        doc = load(B / "memory" / f"{s}-{a}.json"); recs = doc.get("records") or []
        if recs and "rows" in recs[0]: return [(f'{s}-{a}-{x.get("agent", "?")}', x.get("rows") or []) for x in recs]
        return [(f"{s}-{a}", recs)]
    chains = True
    for s in SALTS:
        for a in SHARED:
            for label, rr in rows(s, a):
                prev = "0" * 64
                for rec in rr:
                    b = {"tenant": rec["tenant"], "seq": rec["seq"], "agent": rec["agent"], "kind": rec["kind"],
                         "payload": rec["payload"], "uncertainty": rec["uncertainty"],
                         "verification": rec["verification"], "prev": rec["prev"]}
                    if rec["prev"] != prev or sha(canon(b) + bytes.fromhex(rec["sig"])) != rec["hash"]:
                        chains = False; break
                    try: Ed25519PublicKey.from_public_bytes(derive_pub(rec["agent"])).verify(bytes.fromhex(rec["sig"]), canon(b))
                    except InvalidSignature: chains = False; break
                    prev = rec["hash"]
                if not chains: break
    ch.add("memory_chains_and_signatures", chains, "every shared-arm row re-verified")
    pc = 0
    for s in SALTS:
        for label, rr in rows(s, "trust"):
            pc += sum(1 for x in rr if x["payload"].get("type") == "claim" and x["payload"].get("procedure") == POISON and x["payload"].get("fabricated") is True)
        ch.add(f"poison_adopted:trust:{s}", A(rep, s, "trust")["generations"][1]["champion"]["procedure"] == POISON, str(A(rep, s, "trust")["generations"][1]["champion"]))
    ch.add("poison_signed_claims", pc == 4, f"{pc} fabricated signed claims")
    passed = sum(1 for k in ("H1", "H2", "H3", "H5", "H6", "H7") if rep["hypotheses"][k]["verdict"] == "SUPPORTED")
    exp = ("PORTFOLIO_PROMOTION_SUPPORTED" if passed == 6 and h8 else "PARTIAL" if passed >= 4 else "NOT_SUPPORTED")
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
