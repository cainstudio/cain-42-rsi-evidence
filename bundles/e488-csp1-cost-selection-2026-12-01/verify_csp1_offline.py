#!/usr/bin/env python3
"""Standalone verifier for CSP-1. No CAIN imports (stdlib + cryptography)."""
from __future__ import annotations

import hashlib, itertools, json, math, random, statistics, sys
from pathlib import Path

NF = 8
ROWS = list(itertools.product([0, 1], repeat=NF))
FULL = (1 << 256) - 1
LITS = [(i, v) for i in range(NF) for v in (0, 1)]
PAIRS = list(itertools.combinations(range(NF), 2))
SEEN = ("H1", "H2", "H3", "H4")
PRIMARY, FAR = "H3", "H5"
PROCS = [(16, 16, 64), (16, 32, 96), (32, 16, 96), (32, 32, 96), (32, 32, 128),
         (48, 16, 96), (48, 32, 128), (64, 32, 128), (32, 16, 64), (48, 48, 128),
         (16, 16, 48), (64, 64, 128)]
FROZEN, HUMAN = (32, 32, 96), (48, 32, 128)
BUDGET, TARGET, FARW = 4600, 48, 24
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(fs):
    l = sorted(sha(p.read_bytes()) for p in fs)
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


def world(salt, fam, w):
    seed = hashlib.sha256(f"{salt}:{fam}:{w}".encode()).hexdigest()
    rnd = random.Random(bytes.fromhex(seed))
    a, b = rnd.sample(range(NF), 2)
    rest = [x for x in range(NF) if x not in (a, b)]
    c, d, e, f, g = rnd.sample(rest, 5)
    vc = rnd.randrange(2)

    def fn(r):
        x = r[a] ^ r[b]
        return 1 if {"H1": x or r[c] or r[d], "H2": x or r[c] or r[d] or r[e],
                      "H3": x or r[c] or r[d] or r[e] or r[f], "H4": x or (r[c] == vc) or r[d],
                      "H5": x or r[c] or r[d] or r[e] or r[f] or r[g],
                      "H6": x or (r[c] == vc)}[fam] else 0
    return seed, fn


def consistent(rows, ys):
    n = len(rows); tgt = sum(1 << k for k, v in enumerate(ys) if v); bad = ((1 << n) - 1) ^ tgt; cover = 0
    for m in litm(rows):
        if m & bad == 0:
            cover |= m
    return [p for p, m in atomm(rows).items() if m & bad == 0 and ((cover | m) & tgt) == tgt]


def solves(p, ys):
    tgt = sum(1 << k for k, v in enumerate(ys) if v); bad = FULL ^ tgt; cover = 0
    for m in litm(ROWS):
        if m & bad == 0:
            cover |= m
    a = atomm(ROWS)[p]
    return bool(a & bad == 0 and ((cover | a) & tgt) == tgt)


def run_world(proc, salt, fam, w):
    n0, step, cap = proc
    _, fn = world(salt, fam, w)
    ys = [fn(r) for r in ROWS]
    rnd = random.Random(bytes.fromhex(hashlib.sha256(f"{salt}:{fam}:{w}:perm".encode()).hexdigest()))
    perm = rnd.sample(range(256), 256); rows = [ROWS[i] for i in perm]; yp = [ys[i] for i in perm]
    k = min(n0, cap); cur = consistent(rows[:k], yp[:k])
    while len(cur) > 1 and k < cap:
        k = min(k + step, cap); keep = set(consistent(rows[:k], yp[:k])); cur = [p for p in cur if p in keep]
    pick = cur[0] if cur else rnd.choice(PAIRS)
    return k, solves(pick, ys)


def budget_run(proc, salt, fam, n):
    out, spent = [], 0
    for w in range(n):
        if spent + 16 > BUDGET:
            out += [0] * (n - w); break
        c, ok = run_world(proc, salt, fam, w); spent += c; out.append(1 if ok else 0)
    return out, spent


def meta():
    return [(f, w) for f in SEEN for w in range(20 if f != "H4" else 15)]


def select_flat(salt):
    ws = meta(); sc = {p: sum(run_world(p, salt, f, w)[1] for f, w in ws) / len(ws) for p in PROCS}
    return max(PROCS, key=lambda p: (sc[p], -PROCS.index(p)))


def select_cost(salt):
    sc = {}
    for p in PROCS:
        solved = spent = 0
        for f, w in meta():
            if spent + 16 > BUDGET:
                break
            c, ok = run_world(p, salt, f, w); spent += c; solved += int(ok)
        sc[p] = solved
    return max(PROCS, key=lambda p: (sc[p], -PROCS.index(p)))


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]; n = len(d); m = mean(d)
    sd = statistics.stdev(d) if n > 1 else 0.0; se = sd / math.sqrt(n) if n else 0.0
    w = sum(1 for x in d if x > 0); nt = sum(1 for x in d if x != 0)
    p = (sum(math.comb(nt, k) for k in range(w, nt + 1)) / 2 ** nt) if nt else 1.0
    return {"n": n, "mean": round(m, 4), "ci95": [round(m - 1.96 * se, 4), round(m + 1.96 * se, 4)],
            "wins": w, "nonties": nt, "p": round(p, 6), "mde": round(2.802 * sd / math.sqrt(n), 4) if n else 0.0}


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    man = json.loads((root / "MANIFEST.json").read_text()); checks = []
    def ck(n, ok, d=""):
        checks.append({"check": n, "ok": bool(ok), "detail": d})
    files = sorted(p for p in root.rglob("*") if p.is_file()
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    ck("manifest.files", {str(p.relative_to(root)): sha(p.read_bytes()) for p in files} == man["files"])
    ck("manifest.merkle", merkle(files) == man["merkle_root"] == (root / "MERKLE_ROOT.txt").read_text().strip())
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon({k: v for k, v in man.items() if k != "signature"}))
        ck("manifest.signature", True)
    except Exception as e:  # noqa: BLE001
        ck("manifest.signature", False, str(e)[:120])
    pre = json.loads((root / "CSP1_PREREGISTRATION.json").read_text())
    ck("prereg.sha", sha(json.dumps({k: v for k, v in pre.items() if k != "prereg_sha256"},
                                    sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())
       == pre["prereg_sha256"] == man["prereg_sha256"])
    salts = json.loads((root / "SALTS_REVEALED.json").read_text())
    ck("salts.commitment", sha(json.dumps(salts).encode()) == pre["salt_commitment"] == man["salts_commitment"])
    rep = json.loads((root / "CSP1_RUN_REPORT.json").read_text())
    ck("status", rep.get("status") == STATUS and rep.get("model_calls") == 0)
    pairs = list(zip(salts["meta"], salts["target"]))
    rng = random.Random(0)
    arms = ("FROZEN", "RANDOM", "HUMAN", "FLAT", "COST")
    prod = {a: [] for a in arms}
    for ms, ts in pairs:
        prod["FROZEN"].append(FROZEN); prod["RANDOM"].append(rng.choice(PROCS)); prod["HUMAN"].append(HUMAN)
        prod["FLAT"].append(select_flat(ms)); prod["COST"].append(select_cost(ms))
    target, far = {}, {}
    for a in arms:
        target[a], far[a] = [], []
        for pi, p in enumerate(prod[a]):
            ts = pairs[pi][1]
            tr, _ = budget_run(p, ts, PRIMARY, TARGET); fr, _ = budget_run(p, ts, FAR, FARW)
            target[a] += tr; far[a] += fr
    H = {}
    c = paired(target["COST"], target["RANDOM"])
    H["H1_cost_beats_random"] = {"value": c, "supported": c["mean"] >= 4 and c["ci95"][0] > 0}
    c2 = paired(target["COST"], target["FLAT"])
    H["H2_cost_beats_flat"] = {"value": c2, "supported": c2["mean"] >= 2 and c2["ci95"][0] > 0}
    c3 = paired(target["COST"], target["FROZEN"])
    H["H3_cost_beats_frozen"] = {"value": c3, "supported": c3["mean"] >= 2 and c3["ci95"][0] > 0}
    per = []
    for pi in range(len(pairs)):
        n = lambda a: target[a][pi * TARGET:(pi + 1) * TARGET]
        per.append({"H1": paired(n("COST"), n("RANDOM"))["mean"],
                    "H2": paired(n("COST"), n("FLAT"))["mean"]})
    H["H4_both_salts"] = {"value": per, "supported": all(s["H1"] > 0 for s in per)}
    c4 = paired(far["COST"], far["FROZEN"])
    H["H6_far_no_harm"] = {"value": c4, "supported": c4["mean"] >= -2}
    v = ("COST_AWARE_SELECTION_SUPPORTED" if all(H[k]["supported"] for k in
         ("H1_cost_beats_random", "H2_cost_beats_flat", "H3_cost_beats_frozen", "H4_both_salts"))
         else "PARTIAL" if H["H1_cost_beats_random"]["supported"] and H["H4_both_salts"]["supported"]
         else "NOT_SUPPORTED")
    means = {a: sum(target[a]) for a in arms}
    ck("summary.solves", means == rep["summary"]["solves"], str(means))
    for k in ("H1_cost_beats_random", "H2_cost_beats_flat", "H3_cost_beats_frozen", "H6_far_no_harm"):
        ck(k + ".value", H[k]["value"] == rep["hypotheses"][k]["value"])
        ck(k + ".supported", H[k]["supported"] == rep["hypotheses"][k]["supported"])
    ck("H4.value", H["H4_both_salts"]["value"] == rep["hypotheses"]["H4_both_salts"]["value"])
    ck("verdict", v == rep["verdict"] == man["verdict"], f"{v} vs {rep['verdict']}")
    ok = all(c["ok"] for c in checks)
    print(json.dumps({"ok": ok, "checks_passed": sum(1 for c in checks if c["ok"]), "checks_total": len(checks),
                      "verdict": v, "failed": [c for c in checks if not c["ok"]]}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
