#!/usr/bin/env python3
"""Standalone verifier for XGR-1 (grammar extension). Stdlib + cryptography only."""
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
A0 = [("rev", 0), ("sort", 0), ("dedup", 0), ("add", 1), ("add", 2), ("add", 3), ("add", 4),
      ("take", 1), ("take", 2), ("take", 3), ("take", 4), ("drop", 1), ("drop", 2), ("drop", 3),
      ("drop", 4), ("filt", 0), ("filt", 1), ("filt", 2), ("filt", 3)]
PAL = [("rot", 1), ("rot", 2), ("rot", 3)]
REPS = 3
F = []


def ck(ok, why):
    if not ok:
        F.append(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def seed(*p):
    return int.from_bytes(hashlib.sha256("|".join(map(str, p)).encode()).digest()[:8], "big")


def shuf(xs, parts):
    xs = list(xs); rng = seed(*parts)
    for i in range(len(xs) - 1, 0, -1):
        rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        j = (rng >> 33) % (i + 1); xs[i], xs[j] = xs[j], xs[i]
    return xs


def ap(t, xs):
    n, k = t
    if n == "rev": return list(reversed(xs))
    if n == "sort": return sorted(xs)
    if n == "dedup":
        s, o = set(), []
        for v in xs:
            if v not in s: s.add(v); o.append(v)
        return o
    if n == "add": return [v + k for v in xs]
    if n == "take": return xs[:k]
    if n == "drop": return xs[k:]
    if n == "filt": return [v for v in xs if v > k]
    if n == "rot":
        if not xs: return []
        k %= len(xs); return (xs[-k:] + xs[:-k]) if k else list(xs)
    raise ValueError(n)


def run(prog, xs):
    out = list(xs)
    for t in prog:
        prost = tuple(t) if isinstance(t, list) else t
        out = ap(prost, out)
    return out


def rows(salt, key, i, n):
    rng = seed(salt, "rows", key, i); out = []
    for _ in range(n):
        rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        ln = 3 + (rng >> 33) % 7; xs = []
        for _ in range(ln):
            rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
            xs.append((rng >> 33) % 7)
        out.append(xs)
    return out


def task(salt, index, kind, need):
    rng = seed(salt, "prog", index); prog = []
    for pos in range(2):
        pool = [("rot", 2)] if (need and pos == 1) else A0
        rng = (rng * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        prog.append(pool[(rng >> 33) % len(pool)])
    prog = tuple(prog)
    tr = rows(salt, f"{index}", 1, 8); te = rows(salt, f"{index}", 2 + 97, 12)
    return {"index": index, "kind": kind,
            "train": [(x, run(prog, x)) for x in tr], "test": [(x, run(prog, x)) for x in te]}


def batches(salt):
    ts = [task(salt, 100 + i, "palette", True) for i in range(18)]
    ts += [task(salt, 200 + i, "declared", False) for i in range(18)]
    return shuf(ts, (salt, "order"))


def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    rep = json.loads((d / "XGR_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.revealed.json").read_text())
    pre = json.loads((d / "XGR_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "XGR_ENGINE_FREEZE.json").read_text())
    ck(rep["status_line"] == S, "status")
    ck(rep["model_calls"] == 0, "no model calls")
    for k in ("salt_1", "salt_2"):
        ck(sha(salts[k].encode()) == frz["salt_commitments"][k], f"commitment {k}")
        ck(pre["salt_commitments"][k] == frz["salt_commitments"][k], f"prereg {k}")

    totals, by = {}, {}
    for b in rep["blocks"]:
        bsalt = f"{b['salt']}::{b['rep']}"
        ts = batches(bsalt)
        for arm in ("FIXED", "EXTEND", "ADAPTIVE", "ORACLE"):
            for row in b["arms"][arm]["rows"]:
                if not row["solved"]:
                    continue
                t = next(x for x in ts if x["index"] == row["task"])
                prog = tuple(tuple(x) for x in row["program"])
                ok = all(run(prog, x) == y for x, y in t["train"]) and \
                     all(run(prog, x) == y for x, y in t["test"])
                ck(ok, f"re-exec {b['salt'][:6]}/{b['rep']}/{arm}/t{row['task']}")
            got = sum(1 for x in b["arms"][arm]["rows"] if x["solved"])
            ck(b["arms"][arm]["solved"] == got, f"count {arm}")
            totals[(b["salt"], arm)] = totals.get((b["salt"], arm), 0) + got
            for k in ("palette", "declared"):
                by[(b["salt"], arm, k)] = by.get((b["salt"], arm, k), 0) + \
                    sum(1 for x in b["arms"][arm]["rows"] if x["kind"] == k and x["solved"])
        # the choice must follow the declared rule: the palette op with the most verified
        # dev solves, ties to the earliest in the palette
        tab = b.get("dev_table") or {}
        order = ["rot(1)", "rot(2)", "rot(3)"]
        best = max(order, key=lambda k: (tab.get(k, {}).get("solved", -1), -order.index(k)))
        ck(list(b["chosen"]) == ["rot", int(best[4])], f"chosen primitive {b['salt'][:6]}/{b['rep']}: {b['chosen']} vs {best}")
        ck(all(k in tab for k in order), f"dev table {b['salt'][:6]}/{b['rep']}")

    names = [salts["salt_1"], salts["salt_2"]]
    H = rep["hypotheses"]
    d1 = [totals[(s, "EXTEND")] - totals[(s, "FIXED")] for s in names]
    ck(H["H1_extension_raises_production"]["delta"] == d1, "H1 value")
    ck(H["H1_extension_raises_production"]["pass"] == all(x >= 5 for x in d1), "H1")
    d2 = [by[(s, "EXTEND", "palette")] - by[(s, "FIXED", "palette")] for s in names]
    ck(H["H2_the_missing_primitive_is_what_pays"]["delta_palette"] == d2, "H2 value")
    ck(H["H2_the_missing_primitive_is_what_pays"]["pass"] == all(x >= 5 for x in d2), "H2")
    d3 = [totals[(s, "ADAPTIVE")] - totals[(s, "EXTEND")] for s in names]
    ck(H["H3_one_chosen_beats_all_three"]["pass"] == all(x >= 0 for x in d3), "H3")
    d4 = [by[(s, "EXTEND", "declared")] - by[(s, "FIXED", "declared")] for s in names]
    ck(H["H4_incumbent_classes_retained"]["pass"] == all(x >= -3 for x in d4), "H4")
    d5 = [by[(s, "ADAPTIVE", "declared")] - by[(s, "FIXED", "declared")] for s in names]
    ck(H["H5_no_false_extension"]["pass"] == all(x >= -3 for x in d5), "H5")
    want = ("GRAMMAR_EXTENSION_SUPPORTED"
            if H["H1_extension_raises_production"]["pass"] and H["H2_the_missing_primitive_is_what_pays"]["pass"]
            else ("PARTIAL" if (H["H1_extension_raises_production"]["pass"]
                                or H["H3_one_chosen_beats_all_three"]["pass"]) else "NOT_SUPPORTED"))
    ck(rep["verdict"] == want, f"verdict ({rep['verdict']} vs {want})")

    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: man[k] for k in ("schema", "study", "name", "files", "public_key") if k in man}
    if Ed25519PublicKey is not None:
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
                bytes.fromhex(man["signature"]), canon(body))
            ck(True, "signature")
        except Exception:
            ck(False, "signature")
    else:
        ck(False, "cryptography")
    leaves = []
    for rel, h in sorted(man["files"].items()):
        p = d / rel
        ck(p.exists(), f"missing {rel}")
        if p.exists():
            ck(sha(p.read_bytes()) == h, f"hash {rel}")
            leaves.append(h)
    for f in ("XGR_RUN_REPORT.json", "XGR_PREREGISTRATION.json", "XGR_ENGINE_FREEZE.json",
              "SALTS.revealed.json", "XGR_DEVIATIONS.json", "XGR_LIMITATIONS.md",
              "XGR_REPORT.md", "verify_xgr_offline.py"):
        ck((d / f).exists(), f"required {f}")
    if (d / "MERKLE_ROOT.txt").exists():
        ck(sha("".join(sorted(leaves)).encode()) == (d / "MERKLE_ROOT.txt").read_text().strip(), "merkle")
    print(json.dumps({"checks_failed": len(F), "failures": F[:20], "verdict": rep["verdict"]}, indent=1))
    sys.exit(0 if not F else 1)


if __name__ == "__main__":
    main()
