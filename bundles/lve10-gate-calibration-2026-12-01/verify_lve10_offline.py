#!/usr/bin/env python3
"""LVE-9 standalone verifier.

Imports no CAIN code. It re-derives the task rows from the revealed salts,
re-interprets every exported successor program itself, recomputes every sealed
accuracy, every mean, every paired contrast and the verdict, and checks the
preregistration / freeze / salt commitments and the signed manifest.

  python3 verify_lve9_offline.py [bundle_dir]
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np

D = 16
ARMS = ("A", "B", "D", "EOLD", "EPAIR", "EBEST")
SESOI = 0.05


def seed(*parts):
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:8], "big")


def label(t, xp):
    if t == 1:
        y = xp[:, 0] & xp[:, 1]
    elif t == 2:
        y = xp[:, 0] | xp[:, 1]
    elif t == 3:
        y = xp[:, 0] ^ xp[:, 1]
    elif t == 4:
        y = xp[:, 0] ^ xp[:, 1] ^ xp[:, 2]
    elif t == 5:
        y = (xp[:, 0] & xp[:, 1]) ^ (xp[:, 2] & xp[:, 3])
    elif t == 6:
        y = (xp[:, 0] | xp[:, 1]) ^ (xp[:, 2] & xp[:, 3])
    elif t == 7:
        y = (xp[:, 0] | xp[:, 1]) & (xp[:, 2] ^ xp[:, 3] ^ xp[:, 4])
    elif t == 8:
        y = (xp[:, 0] ^ xp[:, 1] ^ xp[:, 2]) ^ (xp[:, 3] & xp[:, 4])
    elif t == 9:
        y = xp[:, 0:4].sum(1) >= 3
    else:
        raise ValueError(t)
    return y.astype(np.uint8)


def perm(salt, t, inst):
    return np.random.default_rng(seed(salt, "perm", t, inst)).permutation(D)


def rows(salt, split, t, inst, world, n):
    rng = np.random.default_rng(seed(salt, "rows", split, t, inst, world))
    x = rng.integers(0, 2, size=(n, D), dtype=np.uint8)
    return x, label(t, x[:, perm(salt, t, inst)])


def ev(spec, x):
    t = spec[0]
    if t == "lit":
        return (x[:, spec[1]] == 1) if spec[2] else (x[:, spec[1]] == 0)
    if t == "parity":
        return (x[:, list(spec[1])].sum(1) & 1).astype(bool)
    if t == "maj":
        return x[:, list(spec[1])].sum(1) >= (len(spec[1]) // 2 + 1)
    if t == "and":
        return ev(spec[1], x) & ev(spec[2], x)
    if t == "or":
        return ev(spec[1], x) | ev(spec[2], x)
    if t == "xor":
        return ev(spec[1], x) ^ ev(spec[2], x)
    if t == "mem":
        store = {tuple(r): bool(v) for r, v in zip(spec[1], spec[2])}
        return np.array([store.get(tuple(r), False) for r in x.tolist()], dtype=bool)
    raise ValueError(t)


def paired(vals):
    n = len(vals)
    m = statistics.mean(vals)
    sd = statistics.stdev(vals) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    t = m / se if se else 0.0
    mde = 2.8016 * sd / math.sqrt(n) if n else 0.0
    req = (2.8016 * sd / SESOI) ** 2 if sd else 0.0
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6),
            "t": round(t, 4), "p": round(math.erfc(abs(t) / math.sqrt(2)), 8),
            "ci95": [round(m - 1.96 * se, 6), round(m + 1.96 * se, 6)],
            "mde80": round(mde, 6), "required_n": int(math.ceil(req)),
            "wins": sum(1 for v in vals if v > 0), "losses": sum(1 for v in vals if v < 0)}


def outcome(c):
    if c["p"] < 0.05 and c["mean"] >= SESOI:
        return "CONFIRMED"
    if c["p"] < 0.05 and c["mean"] <= -SESOI:
        return "NEGATIVE"
    if c["p"] < 0.05:
        return "SIGNIFICANT_BELOW_SESOI"
    return "INFORMATIVE_NULL" if c["mde80"] <= SESOI else "UNDERPOWERED"


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def verify(root: Path):
    checks = []

    def ok(name, cond, detail=""):
        checks.append({"check": name, "ok": bool(cond), "detail": detail})

    man = json.loads((root / "MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.serialization import load_pem_public_key
        pub = load_pem_public_key((root / "KEYS/public.pem").read_bytes())
        pub.verify(bytes.fromhex(man["signature"]), canonical(body))
        ok("manifest signature", True)
    except Exception as e:  # noqa
        ok("manifest signature", False, str(e))

    files = {k: v for k, v in man["files"].items()}
    bad = [f for f, h in files.items() if hashlib.sha256((root / f).read_bytes()).hexdigest() != h]
    ok("file hashes", not bad, ",".join(bad))
    lines = sorted(f"{h}  {f}" for f, h in files.items())
    root_hash = hashlib.sha256("\n".join(lines).encode()).hexdigest()
    ok("merkle root", root_hash == (root / "MERKLE_ROOT.txt").read_text().strip(),
       root_hash[:16])

    pre = json.loads((root / "LVE10_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "LVE10_ENGINE_FREEZE.json").read_text())
    ok("prereg hash", hashlib.sha256((root / "LVE10_PREREGISTRATION.json").read_bytes()).hexdigest()
       == frz["prereg_sha256"])
    salts = json.loads((root / "SALTS.revealed.json").read_text())["salts"]
    commit = hashlib.sha256(json.dumps({"salts": salts}, sort_keys=True).encode()).hexdigest()
    ok("salt commitment", commit == json.loads((root / "SALTS.commitment.json").read_text())["sha256"])
    ok("sesoi", pre["decidability"]["sesoi"] == SESOI)
    ok("generations", pre["design"]["generations"] == 6)
    ok("lineages", pre["design"]["lineages"] == 12)

    rows_ = json.loads((root / "LVE10_ROWS.json").read_text())
    data = [r for r in rows_ if r.get("step") != "meta"]
    meta = [r for r in rows_ if r.get("step") == "meta"]
    gens = max(r["gen"] for r in data) + 1
    ok("six generations", gens == 6, str(gens))
    ok("lineages present", len({r["lineage"] for r in data}) == 12)
    ok("two salts", len({r["salt"] for r in data}) == 2)

    # recompute every sealed accuracy from the exported program spec
    cache = {}
    mism = []
    for r in data:
        t = r["fam"]
        key = (r["salt"], t, 2, r["wid"])
        if key not in cache:
            cache[key] = rows(r["salt"], "seal", t, 2, r["wid"], 256)
        sx, sy = cache[key]
        for a in ARMS:
            spec = r[a]["spec"]
            val = float(np.mean(ev(spec, sx) == sy))
            if abs(val - r[a]["sealed"]) > 2e-6:
                mism.append((r["salt"], r["wid"], r["gen"], a, val, r[a]["sealed"]))
    ok("sealed accuracies re-derived", not mism, f"{len(mism)} mismatches; first={mism[:1]}")

    # recompute means / contrasts / verdict
    by = {}
    for r in data:
        for a in ARMS:
            by.setdefault((r["salt"], r["gen"], a), []).append(r[a]["sealed"])
    rep = json.loads((root / "LVE10_RUN_REPORT.json").read_text())
    mean_bad = []
    for s in {r["salt"] for r in data}:
        for g in range(gens):
            for a in ARMS:
                v = statistics.mean(by[(s, g, a)])
                if abs(v - rep["means"][s][str(g)][a]) > 1e-6:
                    mean_bad.append((s, g, a, v, rep["means"][s][str(g)][a]))
    ok("arm means", not mean_bad, str(mean_bad[:1]))

    cells = {(r["salt"], r["wid"], r["gen"]): r for r in data}

    def pv(a, b, g):
        return [r[a]["sealed"] - r[b]["sealed"]
                for (s, w, gg), r in cells.items() if gg == g]

    G = gens - 1
    for key, a, b in ((f"EBEST-A|gen{G}", "EBEST", "A"), (f"EBEST-B|gen{G}", "EBEST", "B"),
                      (f"EBEST-D|gen{G}", "EBEST", "D"), (f"EPAIR-EOLD|gen{G}", "EPAIR", "EOLD"),
                      (f"EBEST-EOLD|gen{G}", "EBEST", "EOLD")):
        c = paired(pv(a, b, G))
        got = rep["contrasts"][key]
        ok(f"contrast {key}", abs(c["mean"] - got["mean"]) < 1e-6
           and c["n"] == got["n"] and outcome(c) == got["outcome"],
           f"{c['mean']} vs {got['mean']}")

    G = gens - 1
    h1 = rep["contrasts"][f"EPAIR-EOLD|gen{G}"]["outcome"]
    h2 = rep["contrasts"][f"EBEST-EOLD|gen{G}"]["outcome"]
    h3 = rep["contrasts"][f"EBEST-B|gen{G}"]["outcome"]
    h5 = rep["contrasts"][f"EBEST-A|gen{G}"]["outcome"]
    expect = ("GATE_CALIBRATION_SUPPORTED" if (h1 == "CONFIRMED" and h3 == "CONFIRMED" and h5 == "CONFIRMED")
              else ("PARTIAL" if (h1 == "CONFIRMED" or h2 == "CONFIRMED") else "NOT_SUPPORTED"))
    ok("verdict recomputed", rep["verdict"] == expect, f"{rep['verdict']} vs {expect}")
    ok("no model calls", rep["model_calls"] == 0)
    ok("meta rows present", len(meta) > 0)
    ok("status line", "AGI: NOT ESTABLISHED" in rep["status_line"]
       and "RSI: EXPERIMENTAL" in rep["status_line"])

    passed = sum(1 for c in checks if c["ok"])
    return {"checks": checks, "passed": passed, "total": len(checks),
            "ok": passed == len(checks)}


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    res = verify(root)
    print(json.dumps({k: v for k, v in res.items() if k != "checks"}, indent=1))
    for c in res["checks"]:
        if not c["ok"]:
            print("FAIL", c["check"], c["detail"])
    sys.exit(0 if res["ok"] else 1)
