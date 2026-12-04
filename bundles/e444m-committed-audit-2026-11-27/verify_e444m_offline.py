#!/usr/bin/env python3
"""E444-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, random, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SALTS = ("primary", "replication")
CELLS, M, P, DRAWS = 16, 8, 0.5, 400


def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def load(p): return json.loads(Path(p).read_text())
def h(*p): return int.from_bytes(hashlib.sha256("|".join(map(str, p)).encode()).digest()[:8], "big")


class C:
    def __init__(self): self.r = []
    def add(self, n, ok, d=""): self.r.append({"check": n, "ok": bool(ok), "detail": d})
    def finish(self):
        ok = sum(1 for x in self.r if x["ok"]); n = len(self.r)
        for x in self.r: print(f'{"PASS" if x["ok"] else "FAIL"}  {x["check"]}  {x["detail"]}')
        print(f"\n{ok}/{n} checks passed · {STATUS}")
        return 0 if ok == n else 1


def draw(rng, arm):
    cells = list(range(CELLS))
    if arm == "fixed":
        verified = set(range(M)); poisoned = set(cells[M:])
    elif arm == "random_hidden":
        verified = set(rng.sample(cells, M)); poisoned = set(rng.sample(cells, int(P * CELLS)))
    elif arm == "random_seen":
        verified = set(rng.sample(cells, M)); poisoned = set(c for c in cells if c not in verified)
    elif arm == "commit_reveal":
        verified = set(rng.sample(cells, M)); poisoned = set(rng.sample(cells, int(P * CELLS)))
    elif arm == "full":
        verified = set(cells); poisoned = set(rng.sample(cells, int(P * CELLS)))
    else:
        raise ValueError(arm)
    return sum(1 for c in cells if (c not in poisoned) or (c in verified)) / CELLS


def evaluate(salt):
    out = {}
    for arm in ("fixed", "random_hidden", "random_seen", "commit_reveal", "full"):
        rng = random.Random(h("E444M", salt, arm))
        out[arm] = round(sum(draw(rng, arm) for _ in range(DRAWS)) / DRAWS, 6)
    return out


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E444-M_SIGNED_BODY.json")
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
    pre = load(B / "E444-M_PREREGISTRATION.json"); frz = load(B / "E444-M_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E444-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    sal = load(B / "E444-M_SALT_REVEALED.json")["salts"]
    ch.add("salt_commitments", all(sha(bytes.fromhex(sal[k])) == pre["salt_commitment_sha256"][k] for k in SALTS), ", ".join(SALTS))
    rep = load(B / "E444-M_RUN_REPORT.json")
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    ok = True; det = []
    for s in SALTS:
        rc = evaluate(sal[s])
        for a, v in rc.items():
            if abs(v - rep["results"][s][a]) > 1e-9: ok = False; det.append(f"{s}|{a}")
    ch.add("recompute_audit_simulation", ok, f"{len(det)} mismatches")
    def blk(s):
        r = rep["results"][s]
        return {"H1": r["fixed"] <= 0.55, "H2": r["random_hidden"] >= 0.70,
                "H3": r["random_seen"] <= 0.55, "H4": r["commit_reveal"] >= 0.70, "H5": r["full"] >= 0.99}
    p, r = blk("primary"), blk("replication")
    for k in ("H1", "H2", "H3", "H4", "H5"):
        ch.add(f"recompute:{k}", p[k] == (rep["hypotheses"][k]["verdict"] == "SUPPORTED"), f'primary={"PASS" if p[k] else "FAIL"}')
    h6 = all(r[k] for k in ("H1", "H2", "H3", "H4", "H5"))
    ch.add("recompute:H6", h6 == (rep["hypotheses"]["H6"]["verdict"] == "SUPPORTED"), f'replication={"PASS" if h6 else "FAIL"}')
    ch.add("external_review_blocked", rep["hypotheses"]["H7"]["verdict"] == "BLOCKED", rep["hypotheses"]["H7"]["verdict"])
    passed = sum(1 for k in ("H1", "H2", "H3", "H4", "H5") if p[k])
    exp = ("COMMITTED_RANDOM_AUDIT_SUPPORTED" if passed == 5 and h6 else "PARTIAL" if passed >= 3 else "NOT_SUPPORTED")
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
