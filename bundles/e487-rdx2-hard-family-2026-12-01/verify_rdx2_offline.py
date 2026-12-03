#!/usr/bin/env python3
"""Standalone verifier for RDX-2. No CAIN imports (stdlib + cryptography).

Re-derives the meta procedures and the primary H3 target rows from the revealed salts,
recomputes every hypothesis and the verdict, and verifies the manifest, prereg hash and
salt commitment.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import random
import statistics
import sys
from pathlib import Path

NF = 8
ROWS = list(itertools.product([0, 1], repeat=NF))
FULL = (1 << 256) - 1
LITS = [(i, v) for i in range(NF) for v in (0, 1)]
PAIRS = list(itertools.combinations(range(NF), 2))
SEEN = ("H1", "H2", "H3", "H4")
FAR = ("H5", "H6")
PRIMARY = "H3"
PROCS = [(16, 16, 64), (16, 32, 96), (32, 16, 96), (32, 32, 96), (32, 32, 128),
         (48, 16, 96), (48, 32, 128), (64, 32, 128), (32, 16, 64), (48, 48, 128),
         (16, 16, 48), (64, 64, 128)]
FROZEN = (32, 32, 96)
HUMAN = (48, 32, 128)
TARGET = 24
GENS = 6
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(files):
    l = sorted(sha(p.read_bytes()) for p in files)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def bits(rows, fn):
    m = 0
    for k, r in enumerate(rows):
        if fn(r):
            m |= 1 << k
    return m


def litm(rows):
    return [bits(rows, lambda r, i=i, v=v: r[i] == v) for (i, v) in LITS]


def atomm(rows):
    return {p: bits(rows, lambda r, p=p: r[p[0]] ^ r[p[1]]) for p in PAIRS}


def make_world(salt, fam, w):
    seed = hashlib.sha256(f"{salt}:{fam}:{w}".encode()).hexdigest()
    rnd = random.Random(bytes.fromhex(seed))
    a, b = rnd.sample(range(NF), 2)
    rest = [x for x in range(NF) if x not in (a, b)]
    c, d, e, f, g = rnd.sample(rest, 5)
    vc = rnd.randrange(2)

    def fn(r):
        x = r[a] ^ r[b]
        y = {"H1": x or r[c] or r[d], "H2": x or r[c] or r[d] or r[e],
             "H3": x or r[c] or r[d] or r[e] or r[f], "H4": x or (r[c] == vc) or r[d],
             "H5": x or r[c] or r[d] or r[e] or r[f] or r[g], "H6": x or (r[c] == vc)}[fam]
        return 1 if y else 0

    return seed, tuple(sorted((a, b))), fn


def consistent(rows, ys):
    n = len(rows)
    tgt = sum(1 << k for k, v in enumerate(ys) if v)
    bad = ((1 << n) - 1) ^ tgt
    cover = 0
    for m in litm(rows):
        if m & bad == 0:
            cover |= m
    return [p for p, m in atomm(rows).items() if m & bad == 0 and ((cover | m) & tgt) == tgt]


def solves(p, ys):
    tgt = sum(1 << k for k, v in enumerate(ys) if v)
    bad = FULL ^ tgt
    cover = 0
    for m in litm(ROWS):
        if m & bad == 0:
            cover |= m
    atom = atomm(ROWS)[p]
    return bool(atom & bad == 0 and ((cover | atom) & tgt) == tgt)


def run_proc(proc, salt, fam, w):
    n0, step, cap = proc
    _, _, fn = make_world(salt, fam, w)
    ys = [fn(r) for r in ROWS]
    rnd = random.Random(bytes.fromhex(hashlib.sha256(f"{salt}:{fam}:{w}:perm".encode()).hexdigest()))
    perm = rnd.sample(range(256), 256)
    rows = [ROWS[i] for i in perm]
    yp = [ys[i] for i in perm]
    k = min(n0, cap)
    cur = consistent(rows[:k], yp[:k])
    while len(cur) > 1 and k < cap:
        k = min(k + step, cap)
        keep = set(consistent(rows[:k], yp[:k]))
        cur = [p for p in cur if p in keep]
    pick = cur[0] if cur else rnd.choice(PAIRS)
    return solves(pick, ys)


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d); m = mean(d); sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    w = sum(1 for x in d if x > 0); nt = sum(1 for x in d if x != 0)
    p = (sum(math.comb(nt, k) for k in range(w, nt + 1)) / 2 ** nt) if nt else 1.0
    return {"n": n, "mean": round(m, 4), "ci95": [round(m - 1.96 * se, 4), round(m + 1.96 * se, 4)],
            "wins": w, "nonties": nt, "p": round(p, 6), "mde": round(2.802 * sd / math.sqrt(n), 4) if n else 0.0}


def neighbours(p):
    n0, st, cap = p
    out = set()
    for dn in (-16, 0, 16):
        for ds in (-16, 0, 16):
            for dc in (-32, 0, 32):
                q = (max(16, min(96, n0 + dn)), max(16, min(64, st + ds)), max(64, min(160, cap + dc)))
                if q != p:
                    out.add(q)
    return sorted(out, key=lambda q: hashlib.sha256(str(q).encode()).hexdigest())[:8]


def flat(salt):
    worlds = [(f, w) for f in SEEN for w in range(20 if f != "H4" else 15)]
    scores = {p: sum(run_proc(p, salt, f, w) for f, w in worlds) / len(worlds) for p in PROCS}
    return max(PROCS, key=lambda p: (scores[p], -PROCS.index(p)))


def active(salt):
    amb = {}
    for f in SEEN:
        vals = []
        for w in range(4):
            _, _, fn = make_world(salt, f, 100 + w)
            ys = [fn(r) for r in ROWS]
            rnd = random.Random(bytes.fromhex(hashlib.sha256(f"{salt}:{f}:{100+w}:perm".encode()).hexdigest()))
            perm = rnd.sample(range(256), 256)
            rows = [ROWS[i] for i in perm]; yp = [ys[i] for i in perm]
            vals.append(len(consistent(rows[:32], yp[:32])))
        amb[f] = statistics.fmean(vals)
    top = sorted(SEEN, key=lambda f: (-amb[f], f))[:2]
    worlds = [(f, w) for f in top for w in range(20)] + \
             [(f, w) for f in SEEN if f not in top for w in range(10)] + \
             [(top[0], w) for w in range(20, 35)]
    scores = {p: sum(run_proc(p, salt, f, w) for f, w in worlds) / len(worlds) for p in PROCS}
    return max(PROCS, key=lambda p: (scores[p], -PROCS.index(p)))


def chain(salt, start):
    sel = [("H1", 0), ("H1", 1), ("H1", 2), ("H2", 0), ("H2", 1), ("H2", 2),
           ("H3", 0), ("H3", 1), ("H3", 2)]
    ver = [("H4", w) for w in range(6)]
    parent = start
    psel = sum(run_proc(parent, salt, f, w) for f, w in sel) / len(sel)
    pver = sum(run_proc(parent, salt, f, w) for f, w in ver) / len(ver)
    hist = [(parent, psel, pver)]
    for _ in range(1, GENS + 1):
        best, bsel, bver = None, -1, -1
        for q in neighbours(parent):
            s = sum(run_proc(q, salt, f, w) for f, w in sel) / len(sel)
            v = sum(run_proc(q, salt, f, w) for f, w in ver) / len(ver)
            if (v, s) > (bver, bsel):
                best, bsel, bver = q, s, v
        if bver > pver + 1e-9 and bsel >= psel - 1e-9:
            parent, psel, pver = best, bsel, bver
        hist.append((parent, psel, pver))
    return parent, hist


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    man = json.loads((root / "MANIFEST.json").read_text())
    checks = []
    def ck(n, ok, d=""):
        checks.append({"check": n, "ok": bool(ok), "detail": d})
    files = sorted(p for p in root.rglob("*") if p.is_file()
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    ck("manifest.files", {str(p.relative_to(root)): sha(p.read_bytes()) for p in files} == man["files"])
    ck("manifest.merkle", merkle(files) == man["merkle_root"] == (root / "MERKLE_ROOT.txt").read_text().strip())
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        body = {k: v for k, v in man.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]), canon(body))
        ck("manifest.signature", True)
    except Exception as e:  # noqa: BLE001
        ck("manifest.signature", False, str(e)[:120])
    pre = json.loads((root / "RDX2_PREREGISTRATION.json").read_text())
    ck("prereg.sha", sha(json.dumps({k: v for k, v in pre.items() if k != "prereg_sha256"}, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()) == pre["prereg_sha256"] == man["prereg_sha256"])
    salts = json.loads((root / "SALTS_REVEALED.json").read_text())
    ck("salts.commitment", sha(json.dumps(salts).encode()) == pre["salt_commitment"] == man["salts_commitment"])
    rep = json.loads((root / "RDX2_RUN_REPORT.json").read_text())
    ck("status", rep.get("status") == STATUS and rep.get("model_calls") == 0)

    pairs = list(zip(salts["meta"], salts["target"]))
    rng = random.Random(0)
    arms = ("FROZEN", "RANDOM", "HUMAN", "FLAT", "ACTIVE") + tuple(f"CHAIN{g}" for g in range(GENS + 1))
    produced = {a: [] for a in arms}
    for ms, ts in pairs:
        f = flat(ms); a = active(ms); ch, hist = chain(ms, f)
        produced["FROZEN"].append(FROZEN); produced["RANDOM"].append(rng.choice(PROCS)); produced["HUMAN"].append(HUMAN)
        produced["FLAT"].append(f); produced["ACTIVE"].append(a)
        for g in range(GENS + 1):
            produced[f"CHAIN{g}"].append(hist[g][0])
    primary = {a: [run_proc(p, pairs[pi][1], PRIMARY, w) for pi, p in enumerate(produced[a]) for w in range(TARGET)]
               for a in arms}
    H = {}
    c = paired(primary["FLAT"], primary["FROZEN"])
    H["H1_meta_selection_works"] = {"value": c, "supported": c["mean"] >= 0.10 and c["ci95"][0] > 0}
    c2 = paired(primary[f"CHAIN{GENS}"], primary["FLAT"])
    H["H2_level_e"] = {"value": c2, "supported": c2["mean"] >= 0.05 and c2["ci95"][0] > 0}
    c3 = paired(primary[f"CHAIN{GENS}"], primary["CHAIN0"])
    H["H3_compounding"] = {"value": c3, "supported": c3["mean"] >= 0.05 and c3["ci95"][0] > 0}
    c4 = paired(primary["ACTIVE"], primary["FLAT"])
    H["H4_director"] = {"value": c4, "supported": c4["mean"] >= 0.05 and c4["ci95"][0] > 0}
    per = []
    for pi in range(len(pairs)):
        n = lambda a: primary[a][pi * TARGET:(pi + 1) * TARGET]
        per.append({"H1": paired(n("FLAT"), n("FROZEN"))["mean"], "H2": paired(n(f"CHAIN{GENS}"), n("FLAT"))["mean"]})
    H["H7_both_salts"] = {"value": per, "supported": all(s["H1"] > 0 and s["H2"] > 0 for s in per)}
    v = ("LEVEL_E_SUPPORTED" if H["H2_level_e"]["supported"] and H["H3_compounding"]["supported"]
         and H["H7_both_salts"]["supported"] and H["H1_meta_selection_works"]["supported"]
         else "DIRECTOR_SELECTION_SUPPORTED" if H["H1_meta_selection_works"]["supported"] and H["H7_both_salts"]["supported"]
         else "PARTIAL" if H["H1_meta_selection_works"]["supported"] or H["H4_director"]["supported"]
         else "NOT_SUPPORTED")
    means = {a: round(mean(primary[a]), 4) for a in arms}
    ck("summary.primary_H3", means == rep["summary"]["primary_H3"], str(means))
    for k in ("H1_meta_selection_works", "H2_level_e", "H3_compounding", "H4_director"):
        ck(f"{k}.value", H[k]["value"] == rep["hypotheses"][k]["value"], str(H[k]["value"]))
        ck(f"{k}.supported", H[k]["supported"] == rep["hypotheses"][k]["supported"])
    ck("H7.value", H["H7_both_salts"]["value"] == rep["hypotheses"]["H7_both_salts"]["value"])
    ck("verdict", v == rep["verdict"] == man["verdict"], f"{v} vs {rep['verdict']}")
    ok = all(c["ok"] for c in checks)
    print(json.dumps({"ok": ok, "checks_passed": sum(1 for c in checks if c["ok"]), "checks_total": len(checks),
                      "verdict": v, "failed": [c for c in checks if not c["ok"]]}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
