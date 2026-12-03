#!/usr/bin/env python3
"""E446-M standalone offline verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, random, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
SALTS = ("primary", "replication")
NS = (8, 12, 16)
DRAWS = 300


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


def select_point(sel, mat, m):
    acc = [sum(mat[i][j] for i in sel) for j in range(m)]
    return max(range(m), key=lambda j: (acc[j], -j))


def select_paired(sel, mat, m):
    inc = 0
    for j in range(1, m):
        wins = sum(1 for i in sel if mat[i][j] and not mat[i][inc])
        losses = sum(1 for i in sel if mat[i][inc] and not mat[i][j])
        if wins >= losses + 2: inc = j
    return inc


def evaluate(mat, salt, n):
    N = len(mat); m = len(mat[0]); rng = random.Random(h("E446M", salt, n))
    out = {"point": [], "paired": [], "oracle": []}
    if n >= N - 1:
        for i in range(N):
            sel = [x for x in range(N) if x != i]; held = [i]
            j = select_point(sel, mat, m); q = select_paired(sel, mat, m)
            out["point"].append(sum(mat[x][j] for x in held) / len(held))
            out["paired"].append(sum(mat[x][q] for x in held) / len(held))
            out["oracle"].append(sum(mat[x][j] for x in held) / len(held))
    else:
        for _ in range(DRAWS):
            sel = rng.sample(range(N), n); held = [x for x in range(N) if x not in sel]
            j = select_point(sel, mat, m); q = select_paired(sel, mat, m)
            out["point"].append(sum(mat[x][j] for x in held) / len(held))
            out["paired"].append(sum(mat[x][q] for x in held) / len(held))
            out["oracle"].append(sum(mat[x][j] for x in held) / len(held))
    return {k: round(sum(v) / len(v), 6) for k, v in out.items()}


def main(argv):
    B = Path(argv[1] if len(argv) > 1 else ".").resolve(); ch = C()
    man = load(B / "MANIFEST.json"); body = load(B / "E446-M_SIGNED_BODY.json")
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
    pre = load(B / "E446-M_PREREGISTRATION.json"); frz = load(B / "E446-M_PREREGISTRATION_FREEZE.json")
    ch.add("preregistration_frozen", sha((B / "E446-M_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], frz["preregistration_sha256"][:16])
    sal = load(B / "E446-M_SALT_REVEALED.json")["salts"]
    ch.add("salt_commitments", all(sha(bytes.fromhex(sal[k])) == pre["salt_commitment_sha256"][k] for k in SALTS), ", ".join(SALTS))
    rep = load(B / "E446-M_RUN_REPORT.json")
    ch.add("source_hash_pinned", rep["source"]["report_sha256"] == pre["source"]["report_sha256"], rep["source"]["report_sha256"][:16])
    ch.add("status_line", rep.get("status") == STATUS, rep.get("status", ""))
    ch.add("no_model_no_spend", rep["design"]["model_calls"] == 0 and rep["design"]["api_spend_usd"] == 0.0, "0 calls, $0")
    ok = True; det = []
    for s in SALTS:
        for n in NS:
            rc = evaluate(rep["matrices"][s], s, n)
            if any(abs(rc[k] - rep["results"][s][f"n{n}"][k]) > 1e-9 for k in ("point", "paired", "oracle")):
                ok = False; det.append(f"{s}|n{n}")
    ch.add("recompute_selection", ok, f"{len(det)} mismatches")
    def blk(s):
        r = rep["results"][s]
        return {"H1": r["n16"]["point"] >= r["n8"]["point"] + 0.05,
                "H2": r["n12"]["paired"] >= r["n12"]["point"] + 0.05,
                "H3": r["n12"]["paired"] >= 0.80,
                "H4": r["n8"]["paired"] >= r["n8"]["point"] + 0.10}
    p, r = blk("primary"), blk("replication")
    for k in ("H1", "H2", "H3", "H4"):
        ch.add(f"recompute:{k}", p[k] == (rep["hypotheses"][k]["verdict"] == "SUPPORTED"), f'primary={"PASS" if p[k] else "FAIL"}')
    h5 = all(r[k] for k in ("H1", "H2", "H3", "H4"))
    ch.add("recompute:H5", h5 == (rep["hypotheses"]["H5"]["verdict"] == "SUPPORTED"), f'replication={"PASS" if h5 else "FAIL"}')
    ch.add("external_review_blocked", rep["hypotheses"]["H6"]["verdict"] == "BLOCKED", rep["hypotheses"]["H6"]["verdict"])
    passed = sum(1 for k in ("H1", "H2", "H3", "H4") if p[k])
    exp = ("PAIRED_SELECTION_RESOLUTION_SUPPORTED" if passed == 4 and h5 else "PARTIAL" if passed >= 2 else "NOT_SUPPORTED")
    ch.add("verdict_rule", rep["verdict"] == exp, f'{rep["verdict"]} (expected {exp})')
    return ch.finish()


if __name__ == "__main__": raise SystemExit(main(sys.argv))
