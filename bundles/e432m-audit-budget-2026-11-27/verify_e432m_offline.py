#!/usr/bin/env python3
"""E432-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, math, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SALTS = ("primary", "replication")
KS = (4, 8, 12, 24, 48, 96, 192)
POLICIES = tuple(f"k{k}" for k in KS) + ("k12_byz20", "k48_byz20", "no_audit", "oracle")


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


def rows_for(salt, seed, k): return sorted(range(256), key=lambda r: hashlib.sha256(f"E432M|{salt}|{seed}|{r}".encode()).digest())[:k]
def flip(salt, seed, r): return int(hashlib.sha256(f"E432M-flip|{salt}|{seed}|{r}".encode()).digest()[0] < int(0.2 * 256))
def score(m, labels, rows):
    if not m: return -1.0
    v = int(m, 16)
    return sum(1 for r in rows if ((v >> r) & 1) == labels[r]) / len(rows)


def choose(w, salt, k, byz=False):
    rows = rows_for(salt, w["seed"], k); t = int(w["truth_mask"], 16)
    labels = {r: ((t >> r) & 1) ^ (flip(salt, w["seed"], r) if byz else 0) for r in rows}
    sc = [(score(m["mask"], labels, rows), -float(m["labels"]), -i, i) for i, m in enumerate(w["members"])]
    sc.sort(reverse=True)
    return bool(w["members"][sc[0][3]]["correct"])


def wilson(p, n, z=1.96):
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(max(0.0, c - h), 6), round(min(1.0, c + h), 6)]


def recompute(rows, salt):
    out = {}; n = len(rows[salt])
    for k in KS:
        p = sum(1 for w in rows[salt] if choose(w, salt, k)) / n
        out[f"k{k}"] = {"point": round(p, 6), "ci": wilson(p, n), "n": n}
    for k, name in ((12, "k12_byz20"), (48, "k48_byz20")):
        p = sum(1 for w in rows[salt] if choose(w, salt, k, True)) / n
        out[name] = {"point": round(p, 6), "ci": wilson(p, n), "n": n}
    out["no_audit"] = round(sum(1 for w in rows[salt] if w["no_audit_correct"]) / n, 6)
    out["oracle"] = round(sum(1 for w in rows[salt] if w["oracle"]) / n, 6)
    return out


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E432-M_SIGNED_BODY.json")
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
    pre = load(B / "E432-M_PREREGISTRATION.json"); frz = load(B / "E432-M_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E432-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    sal = load(B / "E432-M_SALT_REVEALED.json")["salts"]
    ch.add("salt_commitment", sha(bytes.fromhex(sal["audit"])) == pre["salt_commitment_sha256"]["audit"], "audit salt")
    rep = load(B / "E432-M_RUN_REPORT.json")
    ch.add("source_hash_pinned", rep["source"]["report_sha256"] == pre["source"]["report_sha256"], rep["source"]["report_sha256"][:16])
    ch.add("source_seal", rep["source"]["seal"] == "OMEGA-000000596", rep["source"]["seal"])
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    ok = True; det = []
    for s in SALTS:
        rc = recompute(rep["rows"], s)
        for p in POLICIES:
            a = rc[p]; b = rep["results"][s][p]
            if isinstance(a, dict):
                if abs(a["point"] - b["point"]) > 1e-9 or abs(a["ci"][0] - b["ci"][0]) > 1e-9 or abs(a["ci"][1] - b["ci"][1]) > 1e-9:
                    ok = False; det.append(f"{s}|{p}")
            elif abs(a - b) > 1e-9:
                ok = False; det.append(f"{s}|{p}")
    ch.add("recompute_budget_curve", ok, f"{len(det)} mismatches")
    def blk(s):
        r = rep["results"][s]
        h1 = (r["k12"]["point"] < 0.85) or (r["k12"]["ci"][1] - r["k12"]["ci"][0] > 0.20)
        h2 = r["k48"]["point"] >= 0.85
        h3 = r["k48"]["ci"][0] >= 0.70
        h4 = r["k48"]["point"] - r["k12"]["point"] >= 0.05
        h5 = 48 / 256 <= 0.20
        return {"H1": h1, "H2": h2, "H3": h3, "H4": h4, "H5": h5}
    p, r = blk("primary"), blk("replication")
    for k in ("H1", "H2", "H3", "H4", "H5"):
        ch.add(f"recompute:{k}", p[k] == (rep["hypotheses"][k]["verdict"] == "SUPPORTED"), f'primary={"PASS" if p[k] else "FAIL"}')
    h6 = all(r[k] for k in ("H1", "H2", "H3", "H4", "H5"))
    ch.add("recompute:H6", h6 == (rep["hypotheses"]["H6"]["verdict"] == "SUPPORTED"), f'replication={"PASS" if h6 else "FAIL"}')
    ch.add("external_review_blocked", rep["hypotheses"]["H7"]["verdict"] == "BLOCKED", rep["hypotheses"]["H7"]["verdict"])
    passed = sum(1 for k in ("H1", "H2", "H3", "H4", "H5") if p[k])
    exp = ("AUDIT_BUDGET_CURVE_SUPPORTED" if passed == 5 and h6 else "PARTIAL" if passed >= 3 else "NOT_SUPPORTED")
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
