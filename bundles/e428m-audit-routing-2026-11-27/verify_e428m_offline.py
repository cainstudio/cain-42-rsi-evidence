#!/usr/bin/env python3
"""E428-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SALTS = ("primary", "replication")
POLICIES = ("no_audit", "audit_4", "audit_12", "audit_4_byz", "audit_12_byz", "oracle")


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


def audit_rows(salt, seed, k):
    return sorted(range(256), key=lambda r: hashlib.sha256(f"E428M|{salt}|{seed}|{r}".encode()).digest())[:k]


def flipped(salt, seed, row, rate):
    if rate <= 0: return False
    return hashlib.sha256(f"E428M-flip|{salt}|{seed}|{row}".encode()).digest()[0] < int(rate * 256)


def agreement(mask_hex, salt, seed, truth, k, rate):
    if not mask_hex: return -1.0
    mask = int(mask_hex, 16); hit = 0
    for r in audit_rows(salt, seed, k):
        lab = ((truth >> r) & 1) ^ int(flipped(salt, seed, r, rate))
        hit += int(((mask >> r) & 1) == lab)
    return hit / k


def choose(w, salt, k, rate):
    truth = int(w["truth_mask"], 16); scored = []
    for i, m in enumerate(w["members"]):
        a = agreement(m["mask"], salt, w["seed"], truth, k, rate) if k else -1.0
        scored.append((a, -float(m["labels"]), -i, i))
    scored.sort(reverse=True); idx = scored[0][3]
    return bool(w["members"][idx]["correct"])


def recompute(rows, salt):
    out = {}
    for k, rate, name in ((0, 0.0, "no_audit"), (4, 0.0, "audit_4"), (12, 0.0, "audit_12"),
                          (4, 0.2, "audit_4_byz"), (12, 0.2, "audit_12_byz")):
        if name == "no_audit":
            out[name] = round(sum(1 for w in rows[salt] if w["no_audit_correct"]) / len(rows[salt]), 6)
        else:
            out[name] = round(sum(1 for w in rows[salt] if choose(w, salt, k, rate)) / len(rows[salt]), 6)
    out["oracle"] = round(sum(1 for w in rows[salt] if w["oracle"]) / len(rows[salt]), 6)
    return out


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E428-M_SIGNED_BODY.json")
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
    pre = load(B / "E428-M_PREREGISTRATION.json"); frz = load(B / "E428-M_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E428-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    sal = load(B / "E428-M_SALT_REVEALED.json")["salts"]
    ch.add("salt_commitment", sha(bytes.fromhex(sal["audit"])) == pre["salt_commitment_sha256"]["audit"], "audit salt")
    rep = load(B / "E428-M_RUN_REPORT.json")
    ch.add("source_hash_pinned", rep["source"]["report_sha256"] == pre["source"]["report_sha256"], rep["source"]["report_sha256"][:16])
    ch.add("source_seal", rep["source"]["seal"] == "OMEGA-000000594" and pre["source"]["seal"] == "OMEGA-000000594", rep["source"]["seal"])
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    hd = man.get("headline", {})
    ch.add("headline_matches_report", hd.get("verdict") == rep["verdict"] and hd.get("primary_audit_12") == rep["results"]["primary"]["audit_12"], f'{hd.get("verdict")} {hd.get("primary_audit_12")}')
    ok = True; det = []
    for s in SALTS:
        rc = recompute(rep["rows"], s)
        for p in POLICIES:
            if abs(rc[p] - rep["results"][s][p]) > 1e-9:
                ok = False; det.append(f"{s}|{p}")
    ch.add("recompute_audit_policies", ok, f"{len(det)} mismatches")
    def blk(s):
        r = rep["results"][s]
        return {"H1": r["audit_12"] >= 0.80, "H2": r["audit_12"] - r["no_audit"] >= 0.20,
                "H3": r["audit_4"] - r["no_audit"] >= 0.10, "H4": r["audit_12_byz"] - r["no_audit"] >= 0.10,
                "H5": 12 / 256 <= 0.05}
    p, r = blk("primary"), blk("replication")
    for k in ("H1", "H2", "H3", "H4", "H5"):
        ch.add(f"recompute:{k}", p[k] == (rep["hypotheses"][k]["verdict"] == "SUPPORTED"), f'primary={"PASS" if p[k] else "FAIL"}')
    h6 = all(r[k] for k in ("H1", "H2", "H3", "H4", "H5"))
    ch.add("recompute:H6", h6 == (rep["hypotheses"]["H6"]["verdict"] == "SUPPORTED"), f'replication={"PASS" if h6 else "FAIL"}')
    ch.add("external_review_blocked", rep["hypotheses"]["H7"]["verdict"] == "BLOCKED", rep["hypotheses"]["H7"]["verdict"])
    passed = sum(1 for k in ("H1", "H2", "H3", "H4", "H5") if p[k])
    exp = ("EXTERNAL_AUDIT_ROUTING_SUPPORTED" if passed == 5 and h6 else "PARTIAL" if passed >= 3 else "NOT_SUPPORTED")
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
