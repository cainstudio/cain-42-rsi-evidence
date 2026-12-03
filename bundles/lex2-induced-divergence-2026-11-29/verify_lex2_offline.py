#!/usr/bin/env python3
"""Standalone verifier for LEX-2 (induced divergence, then exchange).

Stdlib + cryptography only. Rebuilds both disjoint curricula and the mixed phase-2 batch
from the revealed salts, re-executes every reported solved program on the visible AND
sealed rows, recomputes the hypotheses from the stored rows, and checks the signed
manifest and Merkle root.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except Exception:  # pragma: no cover
    Ed25519PublicKey = None

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
FD = {"rev": (0,), "sort": (0,), "dedup": (0,), "add": (1, 2, 3, 4),
      "take": (1, 2, 3, 4), "drop": (1, 2, 3, 4), "filt": (0, 1, 2, 3)}
FAM = tuple(FD)
GENS, BATCH, CL, REPS = 3, 20, 10, 3
FAILS = []


def chk(ok, why):
    if not ok:
        FAILS.append(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def seed(*p):
    return int.from_bytes(hashlib.sha256("|".join(map(str, p)).encode()).digest()[:8], "big")


def shuf(items, parts):
    xs = list(items); rng = seed(*parts)
    for i in range(len(xs) - 1, 0, -1):
        rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        j = (rng >> 33) % (i + 1); xs[i], xs[j] = xs[j], xs[i]
    return xs


def ap(t, xs):
    n, p = t
    if n == "rev": return list(reversed(xs))
    if n == "sort": return sorted(xs)
    if n == "dedup":
        s, o = set(), []
        for v in xs:
            if v not in s: s.add(v); o.append(v)
        return o
    if n == "add": return [v + p for v in xs]
    if n == "take": return xs[:p]
    if n == "drop": return xs[p:]
    if n == "filt": return [v for v in xs if v > p]
    raise ValueError(n)


def run(prog, xs):
    out = list(xs)
    for t in prog:
        out = ap(tuple(t) if isinstance(t, list) else t, out)
    return out


def rows(salt, sk, i, n):
    rng = seed(salt, "rows", "|".join(sk), i); out = []
    for _ in range(n):
        rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        ln = 3 + (rng >> 33) % 7; xs = []
        for _ in range(ln):
            rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
            xs.append((rng >> 33) % 7)
        out.append(xs)
    return out


def task(salt, sk, idx, kind):
    rng = seed(salt, "params", "|".join(sk), idx); prog = []
    for f in sk:
        d = FD[f]
        rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        prog.append((f, d[(rng >> 33) % len(d)]))
    prog = tuple(prog)
    tr = rows(salt, sk, idx * 2 + 1, 8); te = rows(salt, sk, idx * 2 + 2 + 97, 12)
    return {"index": idx, "kind": kind,
            "train": [(x, run(prog, x)) for x in tr], "test": [(x, run(prog, x)) for x in te]}


def worlds(salt):
    pool = shuf([(a, b, c) for a in FAM for b in FAM for c in FAM], (salt, "lexpool"))
    curA, curB = pool[:CL], pool[CL:2 * CL]
    A, B = [], []
    for g in range(GENS):
        a, b = [], []
        if g == 0:
            for sk in curA:
                for _ in range(2):
                    a.append(task(salt, sk, g * 100 + len(a), "curriculum"))
            for sk in curB:
                for _ in range(2):
                    b.append(task(salt, sk, g * 100 + len(b), "curriculum"))
        else:
            for j in range(12):
                a.append(task(salt, curA[(g * 5 + j) % len(curA)], g * 100 + len(a), "redraw"))
                b.append(task(salt, curB[(g * 5 + j) % len(curB)], g * 100 + len(b), "redraw"))
            for k, sk in enumerate(pool[2 * CL + (g - 1) * 4: 2 * CL + g * 4]):
                a.append(task(salt, sk, g * 100 + len(a), "new"))
                b.append(task(salt, sk, g * 100 + 50 + len(b), "new"))
        A.append(a[:BATCH]); B.append(b[:BATCH])
    p2 = []
    for j in range(6):
        p2.append(task(salt, curA[(j * 3) % CL], 500 + j, "A_class"))
    for j in range(6):
        p2.append(task(salt, curB[(j * 5) % CL], 600 + j, "B_class"))
    for sk in pool[2 * CL + 12: 2 * CL + 20]:
        p2.append(task(salt, sk, 700 + len(p2), "new"))
    return A, B, p2


def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    rep = json.loads((d / "LEX2_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.revealed.json").read_text())
    pre = json.loads((d / "LEX2_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "LEX2_ENGINE_FREEZE.json").read_text())
    chk(rep["status_line"] == S, "status line")
    chk(rep["model_calls"] == 0, "no model calls")
    for k in ("salt_1", "salt_2"):
        chk(sha(salts[k].encode()) == frz["salt_commitments"][k], f"commitment {k}")
        chk(pre["salt_commitments"][k] == frz["salt_commitments"][k], f"prereg {k}")

    totals, per = {}, {}
    for b in rep["blocks"]:
        bsalt = f"{b['salt']}::{b['rep']}"
        A, B, p2 = worlds(bsalt)
        for phase in ("phase1", "ISOLATED", "EXCHANGE", "RETRIEVED"):
            for row in b["rows"][phase]:
                if not row["solved"]:
                    continue
                idx = row["task"]
                if phase == "phase1":
                    own_worlds = A if row["owner"] == "A" else B
                    t = next(x for g in own_worlds for x in g if x["index"] == idx)
                else:
                    t = next(x for x in p2 if x["index"] == idx)
                prog = tuple(tuple(x) for x in row["program"])
                ok = all(run(prog, x) == y for x, y in t["train"]) and \
                     all(run(prog, x) == y for x, y in t["test"])
                chk(ok, f"re-exec {b['salt'][:6]}/{b['rep']}/{phase}/t{idx}")
                if phase != "phase1" and row["foreign"]:
                    fo = row.get("from_owner")
                    chk(fo is not None and fo != row["owner"], f"foreign {phase}/t{idx}")
        for arm in ("ISOLATED", "EXCHANGE", "RETRIEVED"):
            got = sum(1 for x in b["rows"][arm] if x["solved"])
            chk(b["arms"][arm]["solved"] == got, f"count {b['salt'][:6]}/{b['rep']}/{arm}")
            totals[(b["salt"], arm)] = totals.get((b["salt"], arm), 0) + got
            for o in ("A", "B"):
                for k in ("A_class", "B_class", "new"):
                    per[(b["salt"], b["rep"], arm, o, k)] = sum(
                        1 for x in b["rows"][arm]
                        if x["owner"] == o and x["kind"] == k and x["solved"])

    names = [salts["salt_1"], salts["salt_2"]]
    H = rep["hypotheses"]
    d1 = [totals[(s, "EXCHANGE")] - totals[(s, "ISOLATED")] for s in names]
    chk(H["H1_exchange_raises_production"]["pass"] == all(x >= 3 for x in d1), "H1")
    chk(H["H1_exchange_raises_production"]["delta"] == d1, "H1 value")
    f2 = [b["arms"]["EXCHANGE"]["foreign_solves"] for b in rep["blocks"]]
    chk(H["H2_foreign_capabilities_carry_the_gain"]["foreign_per_block"] == f2, "H2 value")
    chk(H["H2_foreign_capabilities_carry_the_gain"]["pass"] == all(x >= 5 for x in f2), "H2")
    cross = []
    for s in names:
        cross.append([sum(per[(s, r, "EXCHANGE", "A", "B_class")] for r in range(REPS)),
                      sum(per[(s, r, "EXCHANGE", "B", "A_class")] for r in range(REPS))])
    chk(H["H3_classes_cross_the_boundary"]["cross"] == cross, "H3 value")
    chk(H["H3_classes_cross_the_boundary"]["pass"] == all(min(c) >= 4 for c in cross), "H3")
    own = [[sum(per[(s, r, "EXCHANGE", "A", "A_class")] - per[(s, r, "ISOLATED", "A", "A_class")]
                for r in range(REPS)),
            sum(per[(s, r, "EXCHANGE", "B", "B_class")] - per[(s, r, "ISOLATED", "B", "B_class")]
                for r in range(REPS))] for s in names]
    chk(H["H4_no_own_class_regression"]["own_delta"] == own, "H4 value")
    chk(H["H4_no_own_class_regression"]["pass"] == all(min(o) >= -2 for o in own), "H4")
    d5 = [totals[(s, "RETRIEVED")] - totals[(s, "ISOLATED")] for s in names]
    chk(H["H5_cheap_import_also_works"]["pass"] == all(x >= 3 for x in d5), "H5")
    newreg = [[sum(per[(s, r, "EXCHANGE", "A", "new")] - per[(s, r, "ISOLATED", "A", "new")]
                   for r in range(REPS)),
               sum(per[(s, r, "EXCHANGE", "B", "new")] - per[(s, r, "ISOLATED", "B", "new")]
                   for r in range(REPS))] for s in names]
    chk(H["H6_no_new_class_regression"]["pass"] == all(min(n) >= -2 for n in newreg), "H6")
    want = ("INDUCED_DIVERGENCE_EXCHANGE_SUPPORTED"
            if H["H1_exchange_raises_production"]["pass"] and H["H3_classes_cross_the_boundary"]["pass"]
            else ("PARTIAL" if (H["H1_exchange_raises_production"]["pass"]
                                or H["H5_cheap_import_also_works"]["pass"]) else "NOT_SUPPORTED"))
    chk(rep["verdict"] == want, f"verdict ({rep['verdict']} vs {want})")

    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: man[k] for k in ("schema", "study", "name", "files", "public_key") if k in man}
    if Ed25519PublicKey is not None:
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
                bytes.fromhex(man["signature"]), canon(body)); chk(True, "signature")
        except Exception:
            chk(False, "signature")
    else:
        chk(False, "cryptography")
    leaves = []
    for rel, h in sorted(man["files"].items()):
        p = d / rel; chk(p.exists(), f"missing {rel}")
        if p.exists():
            chk(sha(p.read_bytes()) == h, f"hash {rel}"); leaves.append(h)
    for f in ("LEX2_RUN_REPORT.json", "LEX2_PREREGISTRATION.json", "LEX2_ENGINE_FREEZE.json",
              "SALTS.revealed.json", "LEX2_DEVIATIONS.json", "LEX2_LIMITATIONS.md",
              "LEX2_REPORT.md", "verify_lex2_offline.py"):
        chk((d / f).exists(), f"required {f}")
    if (d / "MERKLE_ROOT.txt").exists():
        chk(sha("".join(sorted(leaves)).encode()) == (d / "MERKLE_ROOT.txt").read_text().strip(), "merkle")
    print(json.dumps({"checks_failed": len(FAILS), "failures": FAILS[:20], "verdict": rep["verdict"]}, indent=1))
    sys.exit(0 if not FAILS else 1)


if __name__ == "__main__":
    main()
