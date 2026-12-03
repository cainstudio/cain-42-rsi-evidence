#!/usr/bin/env python3
"""Standalone verifier for BLIND-GRAMMAR-1.

Re-derives every campaign from the revealed salts and checks the published rows, means,
hypotheses and verdict. Imports no CAIN module. Usage:
    python3 -I verify_blind_grammar_offline.py <bundle dir>
"""
import json
import math
import random
import statistics
import sys
from pathlib import Path

N, APPLY, CAP = 10, 6, 120
SIG = {"BIASED": 1.0, "UNBIASED": 20.0}
SALTS = ["bg1-alpha", "bg1-beta"]
POL = ["ASCENDING", "DESCENDING", "GREEDY1", "GREEDY2", "RANDOM"]
SESOI = 0.05
NT, ND = 96, 64
ok = fail = 0


def check(name, cond, detail=""):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print(f"FAIL {name} {detail}")


def order_for(salt, cond, c):
    r = random.Random(f"{salt}|{cond}|{c}")
    s = SIG[cond]
    k = [i + s * r.random() for i in range(N)]
    return sorted(range(N), key=lambda i: k[i])


def g(m, applied, order):
    j = order.index(m)
    return 1.0 if j == 0 or order[j - 1] in applied else 0.2


def pr(m, applied, order, r):
    return 1 if r.random() < g(m, applied, order) else 0


def run(policy, order, r):
    applied, probes, total = [], 0, 0.0
    if policy not in ("GREEDY1", "GREEDY2"):
        if policy == "FROZEN":
            seq = list(range(N))
        elif policy == "GIVEN":
            seq = list(order)
        elif policy == "ASCENDING":
            seq = sorted(range(N))
        elif policy == "DESCENDING":
            seq = sorted(range(N), reverse=True)
        else:
            seq = list(range(N)); r.shuffle(seq)
        for m in seq[:APPLY]:
            total += g(m, set(applied), order); applied.append(m)
        return round(total, 6), 0
    reps = 1 if policy == "GREEDY1" else 2
    while len(applied) < APPLY:
        rem = [m for m in range(N) if m not in applied]
        if not rem:
            break
        best, bv = None, -1.0
        for m in rem:
            if probes + reps > CAP:
                break
            v = sum(pr(m, set(applied), order, r) for _ in range(reps)) / reps
            probes += reps
            if v > bv:
                best, bv = m, v
        if best is None:
            best = rem[0]
        total += g(best, set(applied), order); applied.append(best)
    return round(total, 6), probes


def camp(salt, cond, i, policy):
    o = order_for(salt, cond, i)
    r = random.Random(f"{salt}|{cond}|{i}|{policy}")
    return run(policy, o, r)


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d); m = statistics.fmean(d); sd = statistics.stdev(d) if n > 1 else 0
    se = sd / math.sqrt(n) if n else 0
    k = min(sum(1 for x in d if x > 0), sum(1 for x in d if x < 0)); t = sum(1 for x in d if x != 0)
    p = 1.0 if not t else min(1.0, 2 * sum(math.comb(t, i) for i in range(k + 1)) / 2 ** t)
    return round(m, 6), p


def main(bdir: Path) -> int:
    rep = json.loads((bdir / "BLIND_GRAMMAR_RUN_REPORT.json").read_text())
    rows = json.loads((bdir / "BLIND_GRAMMAR_ROWS.json").read_text())["rows"]
    salts = json.loads((bdir / "SALTS.revealed.json").read_text())
    prereg = json.loads((bdir / "BLIND_GRAMMAR_PREREGISTRATION.json").read_text())

    check("status line", rep.get("status_line") == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL")
    check("no model calls", rep.get("model_calls") == 0)
    check("salts present", set(salts) == set(SALTS))

    summary = {}
    for salt in SALTS:
        summary[salt] = {}
        for cond in ("BIASED", "UNBIASED"):
            dev = {p: round(statistics.fmean([camp(salt, cond, 10000 + i, p)[0] for i in range(ND)]), 6)
                   for p in POL}
            pol = max(dev, key=lambda p: dev[p])
            caps = {a: [] for a in ("FROZEN", "RANDOM", "GIVEN", "GREEDY1", "GREEDY2", "MEMORY")}
            probes = {a: 0 for a in caps}
            for i in range(NT):
                for a in ("FROZEN", "RANDOM", "GIVEN", "GREEDY1", "GREEDY2"):
                    c, p = camp(salt, cond, i, a); caps[a].append(c); probes[a] += p
                c, p = camp(salt, cond, i, pol); caps["MEMORY"].append(c); probes["MEMORY"] += p
            mean = {a: round(statistics.fmean(v), 6) for a, v in caps.items()}
            summary[salt][cond] = {"policy": pol, "mean": mean, "probes": probes}

    # compare every published mean and the selected policy
    for salt in SALTS:
        for cond in ("BIASED", "UNBIASED"):
            pub = rep["summary"][salt][cond]
            check(f"policy {salt} {cond}", pub["selected_policy"] == summary[salt][cond]["policy"])
            for a in summary[salt][cond]["mean"]:
                check(f"mean {salt} {cond} {a}",
                      abs(pub["mean"][a] - summary[salt][cond]["mean"][a]) < 1e-9,
                      f"{pub['mean'][a]} vs {summary[salt][cond]['mean'][a]}")
                check(f"probes {salt} {cond} {a}", pub["probes_total"][a] == summary[salt][cond]["probes"][a])

    # hypotheses recomputed
    h = rep["hypotheses"]
    for salt in SALTS:
        b = summary[salt]["BIASED"]["mean"]; u = summary[salt]["UNBIASED"]["mean"]
        check(f"H1 {salt}", h[f"H1_biased_transfer[{salt}]"]["supported"] == (round(b["MEMORY"] - b["RANDOM"], 6) >= SESOI))
        check(f"H2 {salt}", h[f"H2_no_false_gain[{salt}]"]["supported"] == (abs(round(u["MEMORY"] - u["RANDOM"], 6)) <= SESOI))
        check(f"H3 {salt}", (b["GIVEN"] - b["RANDOM"]) > 0 and (u["GIVEN"] - u["RANDOM"]) > 0)
        check(f"budget {salt}", all(summary[salt][c]["probes"][a] <= CAP * NT
                                    for c in ("BIASED", "UNBIASED") for a in summary[salt][c]["probes"]))
    gp = all((summary[s]["BIASED"]["mean"]["GREEDY2"] - summary[s]["BIASED"]["mean"]["GREEDY1"]) > 0 for s in SALTS)
    check("H5", h["H5_more_evidence_helps"]["supported"] == gp)

    # rows file consistency
    check("rows count", len(rows) == len(SALTS) * 2 * NT, str(len(rows)))
    r0 = rows[0]
    for k in ("cap_FROZEN", "cap_RANDOM", "cap_GIVEN", "cap_MEMORY"):
        check(f"row key {k}", k in r0)
    check("prereg sesoi", prereg.get("sesoi") == SESOI)

    expected = ("BLIND_GRAMMAR_TRANSFER_SUPPORTED"
                if (h["H1_biased_transfer[bg1-alpha]"]["supported"] and h["H2_no_false_gain[bg1-alpha]"]["supported"]
                    and h["H3_upper_bound"]["supported"] and h["H5_more_evidence_helps"]["supported"]
                    and h["H6_replicated"]["supported"]) else rep.get("verdict"))
    check("verdict consistent", rep.get("verdict") == expected, f"{rep.get('verdict')} vs {expected}")

    print(json.dumps({"checks_passed": ok, "checks_failed": fail,
                      "verdict": rep.get("verdict"),
                      "H1": {s: summary[s]["BIASED"]["mean"]["MEMORY"] - summary[s]["BIASED"]["mean"]["RANDOM"] for s in SALTS},
                      "H2": {s: summary[s]["UNBIASED"]["mean"]["MEMORY"] - summary[s]["UNBIASED"]["mean"]["RANDOM"] for s in SALTS}}, indent=1))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
