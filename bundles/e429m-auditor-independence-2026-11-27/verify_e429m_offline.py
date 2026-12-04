#!/usr/bin/env python3
"""E429-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SALTS = ("primary", "replication")
POLICIES = ("no_audit", "independent_20", "coherent_20", "coherent_50", "captured_target", "two_independent", "oracle")
K = 12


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


def rows_of(salt, seed):
    return sorted(range(256), key=lambda r: hashlib.sha256(f"E429M|{salt}|{seed}|{r}".encode()).digest())[:K]


def iflip(salt, seed, row, rate):
    return 0 if rate <= 0 else int(hashlib.sha256(f"E429M-flip|{salt}|{seed}|{row}".encode()).digest()[0] < int(rate * 256))


def cflip(salt, row, rate):
    return 0 if rate <= 0 else int(hashlib.sha256(f"E429M-coh|{salt}|{row}".encode()).digest()[0] < int(rate * 256))


def score(mask_hex, labels, rows):
    if not mask_hex: return -1.0
    m = int(mask_hex, 16)
    return sum(1 for r in rows if ((m >> r) & 1) == labels[r]) / len(rows)


def choose(w, salt, labels):
    rows = rows_of(salt, w["seed"]); sc = []
    for i, m in enumerate(w["members"]):
        sc.append((score(m["mask"], labels, rows), -float(m["labels"]), -i, i))
    sc.sort(reverse=True)
    return bool(w["members"][sc[0][3]]["correct"])


def labels_for(w, salt, mode):
    rows = rows_of(salt, w["seed"]); t = int(w["truth_mask"], 16)
    if mode == "independent_20":
        return {r: ((t >> r) & 1) ^ iflip(salt, w["seed"], r, 0.2) for r in rows}
    if mode == "coherent_20":
        return {r: ((t >> r) & 1) ^ cflip(salt, r, 0.2) for r in rows}
    if mode == "coherent_50":
        return {r: ((t >> r) & 1) ^ cflip(salt, r, 0.5) for r in rows}
    if mode == "captured_target":
        bad = [m for m in w["members"] if not m["correct"] and m["mask"]]
        if not bad: return {r: (t >> r) & 1 for r in rows}
        g = int(bad[0]["mask"], 16)
        return {r: (g >> r) & 1 for r in rows}
    raise ValueError(mode)


def two(w, salt):
    rows = rows_of(salt, w["seed"]); t = int(w["truth_mask"], 16)
    l1 = {r: ((t >> r) & 1) ^ iflip(salt, w["seed"] + 1, r, 0.2) for r in rows}
    l2 = {r: ((t >> r) & 1) ^ iflip(salt, w["seed"] + 2, r, 0.2) for r in rows}
    sc = []
    for i, m in enumerate(w["members"]):
        sc.append((score(m["mask"], l1, rows) + score(m["mask"], l2, rows), -float(m["labels"]), -i, i))
    sc.sort(reverse=True)
    return bool(w["members"][sc[0][3]]["correct"])


def recompute(rows, salt):
    out = {"no_audit": round(sum(1 for w in rows[salt] if w["no_audit_correct"]) / len(rows[salt]), 6),
           "oracle": round(sum(1 for w in rows[salt] if w["oracle"]) / len(rows[salt]), 6),
           "two_independent": round(sum(1 for w in rows[salt] if two(w, salt)) / len(rows[salt]), 6)}
    for mode in ("independent_20", "coherent_20", "coherent_50", "captured_target"):
        out[mode] = round(sum(1 for w in rows[salt] if choose(w, salt, labels_for(w, salt, mode))) / len(rows[salt]), 6)
    return out


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E429-M_SIGNED_BODY.json")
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
    pre = load(B / "E429-M_PREREGISTRATION.json"); frz = load(B / "E429-M_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E429-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    sal = load(B / "E429-M_SALT_REVEALED.json")["salts"]
    ch.add("salt_commitment", sha(bytes.fromhex(sal["audit"])) == pre["salt_commitment_sha256"]["audit"], "audit salt")
    rep = load(B / "E429-M_RUN_REPORT.json")
    ch.add("source_hash_pinned", rep["source"]["report_sha256"] == pre["source"]["report_sha256"], rep["source"]["report_sha256"][:16])
    ch.add("source_seal", rep["source"]["seal"] == "OMEGA-000000596", rep["source"]["seal"])
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    ok = True; det = []
    for s in SALTS:
        rc = recompute(rep["rows"], s)
        for p in POLICIES:
            if abs(rc[p] - rep["results"][s][p]) > 1e-9: ok = False; det.append(f"{s}|{p}")
    ch.add("recompute_audit_policies", ok, f"{len(det)} mismatches")
    def blk(s):
        r = rep["results"][s]
        return {"H1": r["independent_20"] >= 0.80, "H2": r["coherent_20"] >= r["independent_20"] - 0.05,
                "H3": r["captured_target"] <= r["independent_20"] - 0.20,
                "H4": r["two_independent"] >= r["independent_20"] - 0.02, "H5": r["no_audit"] <= 0.55}
    p, r = blk("primary"), blk("replication")
    for k in ("H1", "H2", "H3", "H4", "H5"):
        ch.add(f"recompute:{k}", p[k] == (rep["hypotheses"][k]["verdict"] == "SUPPORTED"), f'primary={"PASS" if p[k] else "FAIL"}')
    h6 = all(r[k] for k in ("H1", "H2", "H3", "H4", "H5"))
    ch.add("recompute:H6", h6 == (rep["hypotheses"]["H6"]["verdict"] == "SUPPORTED"), f'replication={"PASS" if h6 else "FAIL"}')
    ch.add("external_review_blocked", rep["hypotheses"]["H7"]["verdict"] == "BLOCKED", rep["hypotheses"]["H7"]["verdict"])
    passed = sum(1 for k in ("H1", "H2", "H3", "H4", "H5") if p[k])
    exp = ("AUDIT_INDEPENDENCE_IS_BINDING" if passed == 5 and h6 else "PARTIAL" if passed >= 3 else "NOT_SUPPORTED")
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
