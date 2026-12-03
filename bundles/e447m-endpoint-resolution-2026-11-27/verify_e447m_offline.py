#!/usr/bin/env python3
"""E447-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SALTS = ("primary", "replication")
N96 = 96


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


def spear(x, y):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: (v[i], i)); r = [0.0] * len(v)
        for pos, i in enumerate(order): r[i] = pos + 1
        return r
    rx, ry = rank(x), rank(y); n = len(x); mx = sum(rx) / n; my = sum(ry) / n
    num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    den = (sum((rx[i] - mx) ** 2 for i in range(n)) * sum((ry[i] - my) ** 2 for i in range(n))) ** 0.5
    return round(num / den, 6) if den else 0.0


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E447-M_SIGNED_BODY.json")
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
    pre = load(B / "E447-M_PREREGISTRATION.json"); frz = load(B / "E447-M_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E447-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    sal = load(B / "E447-M_SALT_REVEALED.json")["salts"]
    ch.add("salt_commitments", all(sha(bytes.fromhex(sal[k])) == pre["salt_commitment_sha256"][k] for k in SALTS), ", ".join(SALTS))
    rep = load(B / "E447-M_RUN_REPORT.json")
    ch.add("source_hash_pinned", rep["source"]["report_sha256"] == pre["source"]["report_sha256"], rep["source"]["report_sha256"][:16])
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    ok = True; det = []
    for s in SALTS:
        r = rep["results"][s]
        acc96 = [round(sum(1 for w in r["per_world"][j] if w["correct"]) / N96, 6) for j in range(len(r["per_world"]))]
        if any(abs(acc96[j] - r["acc96"][j]) > 1e-9 for j in range(len(acc96))): ok = False; det.append(f"{s}|acc96")
        cov = round(sum(1 for i in range(N96) if any(r["per_world"][j][i]["correct"] for j in range(len(r["per_world"])))) / N96, 6)
        if abs(cov - r["coverage96"]) > 1e-9: ok = False; det.append(f"{s}|cov")
        h1 = [round(sum(1 for i in range(0, 48) if r["per_world"][j][i]["correct"]) / 48, 6) for j in range(len(r["per_world"]))]
        h2 = [round(sum(1 for i in range(48, 96) if r["per_world"][j][i]["correct"]) / 48, 6) for j in range(len(r["per_world"]))]
        if abs(spear(h1, h2) - r["split_half"]) > 1e-9: ok = False; det.append(f"{s}|split")
        if abs(spear(r["acc24"], acc96) - r["spearman_24_96"]) > 1e-9: ok = False; det.append(f"{s}|rho")
    ch.add("recompute_endpoint", ok, f"{len(det)} mismatches")
    def blk(s):
        r = rep["results"][s]
        return {"H1": r["spearman_24_96"] < 0.8, "H2": r["split_half"] >= 0.8,
                "H3": r["best24"] != r["best96"], "H4": r["coverage96"] >= 0.85}
    p, r = blk("primary"), blk("replication")
    for k in ("H1", "H2", "H3", "H4"):
        ch.add(f"recompute:{k}", p[k] == (rep["hypotheses"][k]["verdict"] == "SUPPORTED"), f'primary={"PASS" if p[k] else "FAIL"}')
    h5 = all(r[k] for k in ("H1", "H2", "H4"))
    ch.add("recompute:H5", h5 == (rep["hypotheses"]["H5"]["verdict"] == "SUPPORTED"), f'replication={"PASS" if h5 else "FAIL"}')
    ch.add("external_review_blocked", rep["hypotheses"]["H6"]["verdict"] == "BLOCKED", rep["hypotheses"]["H6"]["verdict"])
    passed = sum(1 for k in ("H1", "H2", "H4") if p[k])
    exp = ("ENDPOINT_RESOLUTION_SUPPORTED" if passed == 3 and h5 else "PARTIAL" if passed >= 2 else "NOT_SUPPORTED")
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
