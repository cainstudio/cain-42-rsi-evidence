#!/usr/bin/env python3
"""Standalone verifier for LEX-1 (cross-lineage exchange).

Imports only the standard library and `cryptography`. It re-implements the task generator
and the program semantics from the revealed salts, re-executes every reported solved
program on the rebuilt task (visible rows AND sealed rows), recomputes the study's
hypotheses from the stored rows, and checks the signed manifest and Merkle root.

  python3 verify_lex_offline.py [bundle_dir]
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
FAMILY_DOMAIN = {"rev": (0,), "sort": (0,), "dedup": (0,), "add": (1, 2, 3, 4),
                 "take": (1, 2, 3, 4), "drop": (1, 2, 3, 4), "filt": (0, 1, 2, 3)}
FAMILIES = tuple(FAMILY_DOMAIN)
TOKENS = tuple((f, p) for f, d in FAMILY_DOMAIN.items() for p in d)
LEN = (3, 9)
N_TR, N_TE = 8, 12
GENS, BATCH, REPS = 3, 20, 3
FAILS = []


def check(ok, why):
    if not ok:
        FAILS.append(why)
    return ok


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def seed(*p):
    return int.from_bytes(hashlib.sha256("|".join(map(str, p)).encode()).digest()[:8], "big")


def shuffled(items, parts):
    xs = list(items)
    rng = seed(*parts)
    for i in range(len(xs) - 1, 0, -1):
        rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        j = (rng >> 33) % (i + 1)
        xs[i], xs[j] = xs[j], xs[i]
    return xs


def apply_op(t, xs):
    n, p = t
    if n == "rev":
        return list(reversed(xs))
    if n == "sort":
        return sorted(xs)
    if n == "dedup":
        s, o = set(), []
        for v in xs:
            if v not in s:
                s.add(v)
                o.append(v)
        return o
    if n == "add":
        return [v + p for v in xs]
    if n == "take":
        return xs[:p]
    if n == "drop":
        return xs[p:]
    if n == "filt":
        return [v for v in xs if v > p]
    raise ValueError(n)


def run(prog, xs):
    out = list(xs)
    for t in prog:
        out = apply_op(tuple(t) if isinstance(t, list) else t, out)
    return out


def rows(salt, sk, i, n):
    rng = seed(salt, "rows", "|".join(sk), i)
    out = []
    for _ in range(n):
        rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        ln = LEN[0] + (rng >> 33) % (LEN[1] - LEN[0] + 1)
        xs = []
        for _ in range(ln):
            rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
            xs.append((rng >> 33) % 7)
        out.append(xs)
    return out


def task(salt, sk, idx, gen, kind):
    rng = seed(salt, "params", "|".join(sk), idx)
    prog = []
    for fam in sk:
        d = FAMILY_DOMAIN[fam]
        rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        prog.append((fam, d[(rng >> 33) % len(d)]))
    prog = tuple(prog)
    tr = rows(salt, sk, idx * 2 + 1, N_TR)
    te = rows(salt, sk, idx * 2 + 2 + 97, N_TE)
    return {"skeleton": tuple(sk), "index": idx, "kind": kind,
            "train": [(x, run(prog, x)) for x in tr],
            "test": [(x, run(prog, x)) for x in te]}


def phase1_batches(salt):
    pool = shuffled([(a, b, c) for a in FAMILIES for b in FAMILIES for c in FAMILIES],
                    (salt, "lexpool"))
    cur = pool[:10]
    out = []
    for g in range(GENS):
        ts = []
        if g == 0:
            for sk in cur:
                for _ in range(2):
                    ts.append(task(salt, sk, g * 100 + len(ts), g, "curriculum"))
        else:
            for j in range(12):
                ts.append(task(salt, cur[(g * 5 + j) % 10], g * 100 + len(ts), g, "redraw"))
            for sk in pool[10 + (g - 1) * 8: 10 + g * 8]:
                ts.append(task(salt, sk, g * 100 + len(ts), g, "new"))
        out.append(ts[:BATCH])
    return out, cur, pool


def phase2_batch(salt, cur, pool):
    ts = []
    for j in range(12):
        ts.append(task(salt, cur[(j * 3) % 10], 500 + j, 9, "redraw"))
    for sk in pool[26:34]:
        ts.append(task(salt, sk, 500 + len(ts), 9, "new"))
    return ts


def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    rep = json.loads((d / "LEX_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.revealed.json").read_text())
    pre = json.loads((d / "LEX_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "LEX_ENGINE_FREEZE.json").read_text())

    check(rep["status_line"] == S, "status line")
    check(rep["model_calls"] == 0, "no model calls")
    for k in ("salt_1", "salt_2"):
        check(sha(salts[k].encode()) == frz["salt_commitments"][k], f"salt commitment {k}")
        check(pre["salt_commitments"][k] == frz["salt_commitments"][k], f"prereg commitment {k}")

    totals = {}
    for blk in rep["blocks"]:
        salt, r = blk["salt"], blk["rep"]
        bsalt = f"{salt}::{r}"
        batches, cur, pool = phase1_batches(bsalt)
        p2 = phase2_batch(bsalt, cur, pool)
        # re-execute every reported solved program
        for phase in ("phase1", "ISOLATED", "EXCHANGE", "RETRIEVED"):
            for row in blk["rows"][phase]:
                if not row["solved"]:
                    continue
                idx = row["task"]
                if phase == "phase1":
                    t = next(x for g in batches for x in g if x["index"] == idx)
                else:
                    t = next(x for x in p2 if x["index"] == idx)
                prog = tuple(tuple(x) for x in row["program"])
                ok = all(run(prog, a) == b for a, b in t["train"]) and \
                     all(run(prog, a) == b for a, b in t["test"])
                check(ok, f"re-execution {salt[:6]}/{r}/{phase}/t{idx}")
                if phase != "phase1" and row["foreign"]:
                    fo = row.get("from_owner")
                    check(fo is not None and fo != row["owner"],
                          f"foreign attribution {salt[:6]}/{r}/{phase}/t{idx}")
        for arm in ("ISOLATED", "EXCHANGE", "RETRIEVED"):
            got = sum(1 for x in blk["rows"][arm] if x["solved"])
            check(blk["arms"][arm]["solved"] == got, f"arm count {salt[:6]}/{r}/{arm}")
            totals[(salt, arm)] = totals.get((salt, arm), 0) + got

    names = [salts["salt_1"], salts["salt_2"]]
    H = rep["hypotheses"]
    d1 = [totals[(s, "EXCHANGE")] - totals[(s, "ISOLATED")] for s in names]
    d2 = [totals[(s, "RETRIEVED")] - totals[(s, "ISOLATED")] for s in names]
    check(H["H1_exchange_raises_production"]["pass"] == all(x >= 2 for x in d1), "H1 rule")
    check(H["H1_exchange_raises_production"]["delta"] == d1, "H1 value")
    check(H["H2_retrieved_exchange_raises_production"]["pass"] == all(x >= 2 for x in d2), "H2 rule")
    check(H["H2_retrieved_exchange_raises_production"]["delta"] == d2, "H2 value")
    foreign = [b["arms"]["EXCHANGE"]["foreign_solves"] + b["arms"]["RETRIEVED"]["foreign_solves"]
               for b in rep["blocks"]]
    check(H["H3_foreign_capabilities_are_used"]["foreign_per_block"] == foreign, "H3 value")
    check(H["H3_foreign_capabilities_are_used"]["pass"] == all(f >= 1 for f in foreign), "H3 rule")
    jac = [b["jaccard"] for b in rep["blocks"]]
    check(H["H4_lineages_diverge"]["pass"] == all(j <= 0.80 for j in jac), "H4 rule")
    wins = []
    for s in names:
        wins.append(sum(1 for b in rep["blocks"] if b["salt"] == s
                        and b["arms"]["RETRIEVED"]["solved"] > b["arms"]["EXCHANGE"]["solved"]))
    check(H["H5_cheap_import_beats_full_import"]["wins_out_of_3"] == wins, "H5 value")
    check(H["H5_cheap_import_beats_full_import"]["pass"] == all(w >= 2 for w in wins), "H5 rule")
    d6 = [sum(b["arms"]["EXCHANGE"]["retention"] - b["arms"]["ISOLATED"]["retention"]
              for b in rep["blocks"] if b["salt"] == s) for s in names]
    check(H["H6_no_retention_regression"]["pass"] == all(x >= -2 for x in d6), "H6 rule")
    core = H["H1_exchange_raises_production"]["pass"] and H["H2_retrieved_exchange_raises_production"]["pass"]
    partial = (H["H3_foreign_capabilities_are_used"]["pass"] and H["H4_lineages_diverge"]["pass"]
               and (H["H1_exchange_raises_production"]["pass"] or
                    H["H2_retrieved_exchange_raises_production"]["pass"]))
    want = "CROSS_LINEAGE_EXCHANGE_SUPPORTED" if core else ("PARTIAL" if partial else "NOT_SUPPORTED")
    check(rep["verdict"] == want, f"verdict rule ({rep['verdict']} vs {want})")

    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: man[k] for k in ("schema", "study", "name", "files", "public_key") if k in man}
    if Ed25519PublicKey is not None:
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
                bytes.fromhex(man["signature"]), canon(body))
            check(True, "manifest signature")
        except Exception:
            check(False, "manifest signature")
    else:
        check(False, "cryptography available")
    leaves = []
    for rel, h in sorted(man["files"].items()):
        p = d / rel
        check(p.exists(), f"missing {rel}")
        if p.exists():
            check(sha(p.read_bytes()) == h, f"hash {rel}")
            leaves.append(h)
    for f in ("LEX_RUN_REPORT.json", "LEX_PREREGISTRATION.json", "LEX_ENGINE_FREEZE.json",
              "SALTS.revealed.json", "LEX_DEVIATIONS.json", "LEX_LIMITATIONS.md",
              "LEX_REPORT.md", "verify_lex_offline.py"):
        check((d / f).exists(), f"required {f}")
    if (d / "MERKLE_ROOT.txt").exists():
        check(sha("".join(sorted(leaves)).encode()) == (d / "MERKLE_ROOT.txt").read_text().strip(),
              "merkle root")
    print(json.dumps({"checks_failed": len(FAILS), "failures": FAILS[:20],
                      "verdict": rep["verdict"]}, indent=1))
    sys.exit(0 if not FAILS else 1)


if __name__ == "__main__":
    main()
