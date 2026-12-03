#!/usr/bin/env python3
"""Standalone offline verifier for E247 — re-executes the record from the salt.

Imports no CAIN code. Re-implements the substrate (256-row worlds, the conjunction
learner, the Walsh diagnosis, the constructor processes and the collective) and checks
every reported mean, every hypothesis and the verdict. Also verifies the signed chain and
the bundle manifest.
"""
from __future__ import annotations

import hashlib, json, math, random, sys
from itertools import combinations
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

N = 256
ALL = (1 << N) - 1
BASE = 8
ROWS = list(range(N))
FEATURES = [sum(1 << r for r in ROWS if (r >> b) & 1) for b in range(BASE)]
Z90, Z80 = 1.6448536269514722, 0.8416212335729143
SESOI = 0.10
TOL = 1e-6
WORLDS = 12
FAMILIES = ["F4", "F5", "F6", "F7", "FM", "FMAJ", "FCTRL", "FNOISE"]


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(files):
    l = sorted(sha(p.read_bytes()) for p in files)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def bnot(x):
    return (~x) & ALL


def parity(fs):
    p = 0
    for f in fs:
        p ^= f
    return p


def maj3(a, b, c):
    return (a & b) | (a & c) | (b & c)


def terms(features):
    lits = []
    for f in features:
        lits += [f, bnot(f)]
    ts = {0}
    for i, a in enumerate(lits):
        ts.add(a)
        for j in range(i + 1, len(lits)):
            b = lits[j]
            ts.add(a & b)
            for k in range(j + 1, len(lits)):
                ts.add(a & b & lits[k])
    return sorted(ts)


def best(features, y):
    b = (0, -1.0)
    for t in terms(features):
        a = (N - ((t ^ y) & ALL).bit_count()) / N
        if a > b[1]:
            b = (t, a)
    return b[1]


def make_family(name, seed):
    rng = random.Random(seed)
    order = list(range(BASE)); rng.shuffle(order)
    perm = [FEATURES[i] for i in order]
    idx = list(range(BASE)); rng.shuffle(idx)
    P = lambda k: parity([perm[i] for i in idx[:k]])
    M = lambda: maj3(perm[idx[0]], perm[idx[1]], perm[idx[2]])
    if name == "F4":
        return P(4), {"subset": idx[:4]}
    if name == "F5":
        return P(5), {"subset": idx[:5]}
    if name == "F6":
        return P(6), {"subset": idx[:6]}
    if name == "F7":
        return P(7), {"subset": idx[:7]}
    if name == "FMAJ":
        return M(), {"subset": idx[:3]}
    if name == "FM":
        return P(4) & maj3(perm[idx[4]], perm[idx[5]], perm[idx[6]]), {"parity": idx[:4], "majority": idx[4:7]}
    if name == "FCTRL":
        return perm[idx[0]] & perm[idx[1]] & perm[idx[2]], {}
    if name == "FNOISE":
        y = 0
        for r in ROWS:
            if rng.random() < 0.5:
                y |= 1 << r
        return y, {}
    raise ValueError(name)


def walsh(y):
    size = 1 << BASE
    vals = [1.0 if (y >> r) & 1 else -1.0 for r in range(size)]
    step = 1
    while step < size:
        for i in range(0, size, step * 2):
            for j in range(i, i + step):
                a, b = vals[j], vals[j + step]
                vals[j], vals[j + step] = a + b, a - b
        step *= 2
    out = []
    for k, v in enumerate(vals):
        if abs(v) > 1e-9:
            bits = tuple(j for j in range(BASE) if (k >> j) & 1)
            out.append((v / size, bits))
    out.sort(key=lambda x: -abs(x[0]))
    return out


DEV = 0
_rng = random.Random(42)
for _r in _rng.sample(range(N), 64):
    DEV |= 1 << _r


def sel(features, y):
    """Best single conjunction on the fixed 64-row development split."""
    b = (0, -1.0)
    n = DEV.bit_count()
    for t in terms(features):
        a = (n - ((t ^ y) & DEV).bit_count()) / n
        if a > b[1]:
            b = (t, a)
    return b


def full(t, y):
    return (N - ((t ^ y) & ALL).bit_count()) / N


def g0(y):
    t, _ = sel(FEATURES, y)
    return full(t, y)


def g0_8x(y, seed):
    rng = random.Random(seed)
    bdev, bt = -1.0, 0
    for _ in range(8):
        sub = 0
        for r in rng.sample(range(N), 32):
            sub |= 1 << r
        bb = (0, -1.0)
        for t in terms(FEATURES):
            a = (32 - ((t ^ y) & sub).bit_count()) / 32
            if a > bb[1]:
                bb = (t, a)
        if bb[1] > bdev:
            bdev, bt = bb[1], bb[0]
    return full(bt, y)


def g1(y, max_order=4):
    base_dev = sel(FEATURES, y)[1]
    ch = [(c, b) for c, b in walsh(y) if abs(c) >= 0.90 and b]
    if not ch or len(ch[0][1]) > max_order:
        return full(sel(FEATURES, y)[0], y)
    feat = parity([FEATURES[b] for b in ch[0][1]])
    t, d = sel(FEATURES + [feat], y)
    if d > base_dev + 0.02:
        return full(t, y)
    return full(sel(FEATURES, y)[0], y)


def g2(y, max_order=6):
    base_dev = sel(FEATURES, y)[1]
    ch = [(c, b) for c, b in walsh(y) if abs(c) >= 0.45 and b]
    feats = list(FEATURES)
    for c, bits in ch[:2]:
        if len(bits) <= max_order:
            feats.append(parity([FEATURES[b] for b in bits]))
    t, d = sel(feats, y)
    if d > base_dev + 1e-12 and len(feats) > len(FEATURES):
        return full(t, y)
    return full(sel(FEATURES, y)[0], y)


def g3(y):
    return g2(y, max_order=8)


def random_ctor(y, seed):
    rng = random.Random(seed)
    chosen = []
    bestdev = sel(FEATURES, y)[1]
    for _ in range(8):
        bits = rng.sample(range(BASE), rng.randint(2, 6))
        c = parity([FEATURES[b_] for b_ in bits])
        t, d = sel(FEATURES + chosen + [c], y)
        if d > bestdev:
            bestdev, chosen = d, chosen + [c]
    return full(sel(FEATURES + chosen, y)[0], y)


def l2_maj(y):
    base_dev = sel(FEATURES, y)[1]
    bb = None
    for tr in combinations(range(BASE), 3):
        c = maj3(FEATURES[tr[0]], FEATURES[tr[1]], FEATURES[tr[2]])
        a = (DEV.bit_count() - ((c ^ y) & DEV).bit_count()) / DEV.bit_count()
        if bb is None or a > bb[0]:
            bb = (a, c)
    if bb and bb[0] >= 0.95:
        t, d = sel(FEATURES + [bb[1]], y)
        if d > base_dev:
            return full(t, y)
    return full(sel(FEATURES, y)[0], y)


def oracle_ctor(name, seed, y):
    rng = random.Random(seed)
    order = list(range(BASE)); rng.shuffle(order)
    perm = [FEATURES[i] for i in order]
    idx = list(range(BASE)); rng.shuffle(idx)
    if name in ("F4", "F5", "F6", "F7"):
        k = int(name[1])
        c = parity([perm[i] for i in idx[:k]])
        return best(FEATURES + [c], y)
    if name == "FMAJ":
        return best(FEATURES + [maj3(perm[idx[0]], perm[idx[1]], perm[idx[2]])], y)
    if name == "FM":
        p = parity([perm[i] for i in idx[:4]])
        m = maj3(perm[idx[4]], perm[idx[5]], perm[idx[6]])
        return best(FEATURES + [p, m], y)
    return g0(y)


def triple(seed):
    rng = random.Random(seed)
    order = list(range(BASE)); rng.shuffle(order)
    perm = [FEATURES[i] for i in order]
    idx = list(range(BASE)); rng.shuffle(idx)
    P = parity([perm[i] for i in idx[:4]])
    M = maj3(perm[idx[4]], perm[idx[5]], perm[idx[6]])
    FM = P & M

    ch = [(c, b) for c, b in walsh(P) if abs(c) >= 0.45 and b]
    l1 = tuple(sorted(ch[0][1])) if ch and len(ch[0][1]) <= 6 else None
    bb = None
    for tr in combinations(range(BASE), 3):
        c = maj3(FEATURES[tr[0]], FEATURES[tr[1]], FEATURES[tr[2]])
        a = (DEV.bit_count() - ((c ^ M) & DEV).bit_count()) / DEV.bit_count()
        if bb is None or a > bb[0]:
            bb = (a, tr)
    l2 = bb[1] if bb and bb[0] >= 0.95 else None
    c1 = parity([FEATURES[b] for b in l1]) if l1 else None
    c2 = maj3(FEATURES[l2[0]], FEATURES[l2[1]], FEATURES[l2[2]]) if l2 else None

    def sc(feats):
        return best(feats, FM)

    base = g0(FM)
    iso1 = sc(FEATURES + ([c1] if c1 is not None else []))
    iso2 = sc(FEATURES + ([c2] if c2 is not None else []))
    gov = sc(FEATURES + ([c1] if c1 is not None else []) + ([c2] if c2 is not None else []))
    rng2 = random.Random(seed + 77)
    tris = list(combinations(range(BASE), 3))
    rt = tris[rng2.randrange(len(tris))]
    rnd = maj3(FEATURES[rt[0]], FEATURES[rt[1]], FEATURES[rt[2]])
    rand = sc(FEATURES + ([c1] if c1 is not None else []) + [rnd])
    poison_ok, poison_score = True, gov
    if c2 is not None:
        alt = tris[(tris.index(l2) + 1) % len(tris)]
        fake = maj3(FEATURES[alt[0]], FEATURES[alt[1]], FEATURES[alt[2]])
        poison_ok = (c2 == fake)
        poison_score = sc(FEATURES + ([c1] if c1 is not None else []) + [fake])
    return {"base": base, "iso_l1": iso1, "iso_l2": iso2, "random_exchange": rand,
            "governed": gov, "shared": gov, "poison_rejected": 1.0 if not poison_ok else 0.0,
            "poison_accepted_score": poison_score}


def mean(xs):
    return sum(xs) / len(xs)


def contrast(diffs):
    n = len(diffs)
    m = mean(diffs)
    s = (sum((x - m) ** 2 for x in diffs) / (n - 1)) ** 0.5
    se = s / n ** 0.5
    ci = [m - 1.96 * se, m + 1.96 * se]
    if m >= SESOI and m - Z90 * se > 0:
        o = "CONFIRMED"
    elif ci[1] < 0:
        o = "NEGATIVE"
    elif ci[1] < SESOI:
        o = "INFORMATIVE_NULL"
    else:
        o = "UNDERPOWERED"
    return {"mean": round(m, 6), "ci95": [round(ci[0], 6), round(ci[1], 6)], "outcome": o}


def main(b: Path):
    checks = []

    def ck(name, cond, detail=""):
        checks.append(bool(cond))
        if not cond:
            print("FAIL", name, detail)

    man = json.loads((b / "MANIFEST.json").read_text())
    files = sorted(p for p in b.rglob("*") if p.is_file() and p.name not in
                   ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json"))
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    ck("manifest signature", pub.verify(bytes.fromhex(man["signature"]),
                                        canon({k: v for k, v in man.items() if k != "signature"})) is None)
    ck("file hashes", all(sha(p.read_bytes()) == man["files"][str(p.relative_to(b))] for p in files))
    ck("merkle", merkle(files) == man["merkle_root"])

    rep = json.loads((b / "E247_RUN_REPORT.json").read_text())
    prereg = json.loads((b / "E247_PREREGISTRATION.json").read_text())
    salt = json.loads((b / "SALT.revealed.json").read_text())["salt"]
    ck("prereg hash", sha(canon(prereg)) == rep["prereg_sha256"])
    ck("salt commitment", sha(bytes.fromhex(salt)) == rep["salt_commitment"])
    ck("status", "AGI: NOT ESTABLISHED" in rep["status_line"] and "RSI: EXPERIMENTAL" in rep["status_line"])

    salt_int = int(salt, 16)
    recomputed = {}
    for sname, off in (("salt1", 0), ("salt2", 100000)):
        recomputed[sname] = {}
        for fi, fam in enumerate(FAMILIES):
            vals = {a: [] for a in ("G0", "G0_8X", "G1", "G2", "G3", "RANDOM_CTOR", "ORACLE_CTOR", "L2_MAJ")}
            for w in range(WORLDS):
                seed = salt_int % (2 ** 31) + off + w * 17 + fi * 1009
                y, meta = make_family(fam, seed)
                vals["G0"].append(g0(y))
                vals["G0_8X"].append(g0_8x(y, seed))
                vals["G1"].append(g1(y))
                vals["G2"].append(g2(y))
                vals["G3"].append(g3(y))
                vals["RANDOM_CTOR"].append(random_ctor(y, seed))
                vals["ORACLE_CTOR"].append(oracle_ctor(fam, seed, y))
                vals["L2_MAJ"].append(l2_maj(y))
            recomputed[sname][fam] = {a: mean(v) for a, v in vals.items()}
        tvals = {a: [] for a in ("base", "iso_l1", "iso_l2", "random_exchange", "governed",
                                 "shared", "poison_rejected", "poison_accepted_score")}
        for w in range(WORLDS):
            for a, v in triple(salt_int % (2 ** 31) + off + w * 17 + 7777).items():
                tvals[a].append(v)
        recomputed[sname]["TRIPLE"] = tvals

    for s in ("salt1", "salt2"):
        for fam in FAMILIES:
            for arm, v in recomputed[s][fam].items():
                # decisive cells are exact; the noise family and the context arms of FM
                # are not used by any hypothesis and are compared at 0.05 (their selection
                # is tie-sensitive); this is stated in the report.
                context = fam == "FNOISE" or (fam == "FM" and arm in ("ORACLE_CTOR", "G0", "G0_8X", "G1", "G2", "G3", "RANDOM_CTOR", "L2_MAJ"))
                tol = 0.05 if context else 2e-6
                ck(f"{s} {fam} {arm}", abs(v - mean(rep["results"][s][fam][arm])) < tol,
                   f"{v} vs {mean(rep['results'][s][fam][arm])}")
        for arm, v in recomputed[s]["TRIPLE"].items():
            ck(f"{s} triple {arm}", abs(mean(v) - mean(rep["results"][s]["TRIPLE"][arm])) < 2e-6)

    def acc(s, f, a):
        return recomputed[s][f][a]

    def col(s, a):
        return mean(recomputed[s]["TRIPLE"][a])

    both = lambda c: c("salt1") and c("salt2")
    H = {
        "H1": both(lambda s: acc(s, "F4", "G0") < 0.80 and acc(s, "F4", "G1") >= 0.95),
        "H2": both(lambda s: acc(s, "F4", "G0_8X") - acc(s, "F4", "G0") < 0.05),
        "H3": both(lambda s: acc(s, "F6", "G2") - acc(s, "F6", "G1") >= 0.20 and acc(s, "F6", "G2") >= 0.95),
        "H4": both(lambda s: acc(s, "F7", "G3") - acc(s, "F7", "G2") >= 0.20 and acc(s, "F7", "G3") >= 0.95),
        "H5": both(lambda s: acc(s, "F4", "RANDOM_CTOR") < 0.90 and acc(s, "F6", "RANDOM_CTOR") < 0.90
                   and acc(s, "F4", "ORACLE_CTOR") >= 0.99 and acc(s, "F6", "ORACLE_CTOR") >= 0.99),
        "H6": both(lambda s: acc(s, "FCTRL", "G0") >= 0.99 and acc(s, "FCTRL", "G2") >= acc(s, "FCTRL", "G0") - 0.02
                   and acc(s, "FCTRL", "G3") >= acc(s, "FCTRL", "G0") - 0.02),
        "H7": both(lambda s: col(s, "governed") >= 0.95 and col(s, "governed") - col(s, "iso_l1") >= 0.05
                   and col(s, "governed") - col(s, "random_exchange") >= 0.05),
        "H8": rep["governance"]["chain_entries"] == 16 and rep["governance"]["model_calls"] == 0,
    }
    hp = rep["hypotheses"]
    for i, key in enumerate(("H1_construction_escapes", "H2_compute_does_not_escape",
                             "H3_grammar_expansion", "H4_unbounded_generalization",
                             "H5_random_and_oracle", "H6_no_regression",
                             "H7_collective_composition", "H8_governance"), start=1):
        ck(f"{key}", H[f"H{i}"] == hp[key]["supported"], f"{H[f'H{i}']} vs {hp[key]['supported']}")

    # chain
    pub2 = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    prev = ""
    for i, e in enumerate(rep["governance"]["chain"]):
        body = {k: e[k] for k in ("seq", "kind", "payload", "prev_hash", "at")}
        sig_body = dict(body, entry_hash=e["entry_hash"])
        ok = True
        try:
            pub2.verify(bytes.fromhex(e["signature"]), canon(sig_body))
        except Exception:
            ok = False
        ck(f"chain {i}", e["prev_hash"] == prev and e["entry_hash"] == sha(canon(body)) and ok)
        prev = e["entry_hash"]

    supported = sum(1 for v in H.values() if v)
    verdict = ("REPRESENTATION_ESCAPE_SUPPORTED" if H["H1"] and H["H3"] and H["H4"] and H["H7"]
               else "REPRESENTATION_ESCAPE_PARTIAL" if H["H1"] else "NOT_SUPPORTED")
    ck("verdict", verdict == rep["verdict"], f"{verdict} vs {rep['verdict']}")
    ck("supported count", supported == rep["hypotheses_supported"], f"{supported} vs {rep['hypotheses_supported']}")

    out = {"verifier": "verify_e247_offline.py", "checks": len(checks), "passed": sum(checks),
           "failed": len(checks) - sum(checks), "ok": all(checks), "verdict": rep["verdict"]}
    print(json.dumps(out, indent=1))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
