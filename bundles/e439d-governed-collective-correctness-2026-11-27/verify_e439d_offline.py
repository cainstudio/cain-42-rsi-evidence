#!/usr/bin/env python3
"""E439-D standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"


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


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E439-D_SIGNED_BODY.json")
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
    pre = load(B / "E439-D_PREREGISTRATION.json"); frz = load(B / "E439-D_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E439-D_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    rep = load(B / "E439-D_RUN_REPORT.json")
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    rows = rep["bundles"]
    ch.add("recompute:H1", all(r["verdict"] == "ALLOWED" for r in rows), f'{sum(1 for r in rows if r["verdict"] == "ALLOWED")}/{len(rows)} ALLOWED')
    ch.add("recompute:H2", all(r["merkle_match"] for r in rows), f'{sum(1 for r in rows if r["merkle_match"])}/{len(rows)} Merkle match')
    cond_ids = {c["id"] for c in rep["conditions"]}
    cited = {t for r in rows for t in r["conditions"]}
    ch.add("recompute:H3", len(cond_ids) == 8 and cond_ids == cited, f"{len(cond_ids)} conditions, cited={sorted(cited)}")
    neg_ok = len(rep["negatives"]) == 4 and all(any(r["bundle"] == n["bundle"] for r in rows) for n in rep["negatives"])
    ch.add("recompute:H4", neg_ok, f'{len(rep["negatives"])} negatives bound to a sealed bundle')
    ch.add("recompute:H5", all(c.get("falsifier") for c in rep["conditions"]), "every condition has a falsifier")
    ch.add("external_review_blocked", rep["hypotheses"]["H6"]["verdict"] == "BLOCKED", rep["hypotheses"]["H6"]["verdict"])
    ch.add("source_index_pinned", isinstance(rep.get("source_index_sha256"), str) and len(rep["source_index_sha256"]) == 64, rep.get("source_index_sha256", "")[:16])
    passed = all(rep["hypotheses"][k]["verdict"] == "SUPPORTED" for k in ("H1", "H2", "H3", "H4", "H5"))
    exp = "GOVERNED_COLLECTIVE_CORRECTNESS_DOCKET_VERIFIED" if passed else "NOT_SUPPORTED"
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
