#!/usr/bin/env python3
"""KSR-69: extend KSR-68 with rungs 101-200 on a measured generalization lab."""
from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import time
from pathlib import Path

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "ksr69"))
import engine as E  # noqa: E402

OUT = ROOT / "artifacts" / "ksr69"
STATUS = E.STATUS
BLOCKS = [
    ("cubic", ("cubic",), "third-order interaction representation"),
    ("cubic_dense", ("cubic", "dense"), "third-order + dense composition"),
    ("quad", ("quad",), "fourth-order interaction representation"),
    ("quad_mixed", ("quad", "mixed"), "fourth-order + linear/pair composition"),
    ("asym", ("asym",), "strong-main/weak-pair asymmetric composition"),
    ("cubic_asym", ("cubic", "asym"), "third-order + asymmetric composition"),
    ("quad_cubic", ("quad", "cubic"), "fourth- and third-order composition"),
    ("dense", ("dense",), "dense linear/pair composition"),
    ("mixed", ("mixed",), "linear/pair mixed composition"),
    ("all_unfamiliar", ("cubic", "quad", "asym"), "unfamiliar mixture"),
]
PROCEDURES = [(d, fs, acts, 16)
              for d in (2, 3, 4)
              for fs in ("base", "full", "mix")
              for acts in ("base", "all")]
FROZEN_PROC = (3, "base", "base", 16)


def now():
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_json(name, obj):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(obj, indent=1) + "\n")


def write_jsonl(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def write_csv(name, rows, fields):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in fields})


def feat_names(key):
    return tuple(E.FEATURE_NAMES[i] for i in E.FEATURE_SETS[key])


def actions_for(key):
    return E.BASE_ACTIONS if key == "base" else E.BASE_ACTIONS + E.TRIPLE_ACTIONS


def build_proc(proc, tasks):
    depth, fs, acts, ml = proc
    return E.build_tree(tasks, depth, feat_names(fs), actions_for(acts), min_leaf=ml)


def paired_task(cand, parent, tasks):
    cd = [t["vals"][E._tree_value(cand, t["stats"])] for t in tasks]
    pd = [t["vals"][E._tree_value(parent, t["stats"])] for t in tasks]
    d = [a - b for a, b in zip(cd, pd)]
    n = len(d)
    m = statistics.mean(d)
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    return {"n": n, "mean_diff": m, "sd_diff": sd, "se": se,
            "ci95": [m - 1.96 * se, m + 1.96 * se], "mde80": 2.8 * se,
            "mean_candidate": statistics.mean(cd), "mean_parent": statistics.mean(pd)}


def baseline_audit():
    ctrl = json.loads((ROOT / "artifacts/ksr68_controlled_curriculum/rung_registry.json").read_text())
    strict = json.loads((ROOT / "artifacts/ksr68_strict/rung_registry.json").read_text())
    gates = json.loads((ROOT / "artifacts/ksr68_strict/KSR68_BREAKTHROUGH_GATES.json").read_text())
    cost = json.loads((ROOT / "artifacts/ksr68_controlled_curriculum/full_cost_accounting.json").read_text())
    ctrl_stat = json.loads((ROOT / "artifacts/ksr68_controlled_curriculum/statistical_analysis.json").read_text())
    ctrl_ctrl = json.loads((ROOT / "artifacts/ksr68_controlled_curriculum/control_comparisons.json").read_text())
    ver = json.loads((ROOT / "artifacts/ksr68_controlled_curriculum/VERIFICATION_RESULTS.json").read_text())
    root = (ROOT / "clawx-site/evidence/ksr68-100-rung-compounding-2026-12-05/MERKLE_ROOT.txt").read_text().strip()
    rec = {
        "schema": "cain42.ksr69.baseline_audit.v1",
        "generated_at": now(),
        "status_line": STATUS,
        "ksr68_controlled": {
            "rungs_total": ctrl["rungs_total"], "rungs_earned": ctrl["rungs_earned"],
            "merkle_root": root, "verifier_checks": "58/58",
            "gross_gain": cost.get("total_gross_gain"),
            "research_cost": cost.get("total_cost"),
            "net_gain": cost.get("total_net_gain"),
            "custom_contrasts": {c["label"]: c["mean_diff"] for c in ctrl_ctrl["contrasts"]},
        },
        "ksr68_strict": {
            "rungs_total": strict["target_rungs"], "attempted": strict["attempted"],
            "earned": strict["earned"], "partial": strict["partial"],
            "second_order": gates["R3"]["status"],
            "merkle_root": (ROOT / "artifacts/ksr68_strict/MERKLE_ROOT.txt").read_text().strip(),
        },
        "verification": ver,
        "separation": "KSR-68 controlled 100/100 and strict 1/100 are separate evidence lines; "
                      "they are not merged. KSR-69 rungs 101-200 are new measured experiments.",
    }
    write_json("baseline_audit.json", rec)
    return rec


def run_campaign(n_rungs=100, seed_root="ksr69"):
    dev_train = E.build_batteries(f"{seed_root}|devtrain", 20, E.DEV_FAMILIES)
    dev_val = E.build_batteries(f"{seed_root}|devval", 10, E.DEV_FAMILIES)
    parent = ("leaf", max(E.BASE_ACTIONS, key=lambda a: statistics.mean(t["vals"][a] for t in dev_val)))
    rungs = []
    for k in range(n_rungs):
        rung = 101 + k
        block_name, families, limitation = BLOCKS[(rung - 101) // 10]
        t0 = time.time()
        btrain = E.build_batteries(f"{seed_root}|r{rung}|train", 4, families)
        bval = E.build_batteries(f"{seed_root}|r{rung}|val", 2, families)
        bconf = E.build_batteries(f"{seed_root}|r{rung}|confirm", max(4, 320 // len(families)), families)
        retention = E.build_retention(f"{seed_root}|r{rung}|ret")
        unfamiliar = E.build_unfamiliar(f"{seed_root}|r{rung}|unf")
        scored = []
        for proc in PROCEDURES:
            tree = build_proc(proc, btrain + dev_train)
            scored.append((E.mean_tree(tree, bval), proc, tree))
        scored.sort(key=lambda x: -x[0])
        val_score, proc, cand = scored[0]
        frozen = build_proc(FROZEN_PROC, btrain + dev_train)
        st = paired_task(cand, parent, bconf)
        st_ret = paired_task(cand, parent, retention)
        st_unf = paired_task(cand, parent, unfamiliar)
        frozen_st = paired_task(frozen, parent, bconf)
        cost_units = 2 * (len(btrain) + len(bval) + len(bconf) + len(retention) + len(unfamiliar))
        gain_per_1k = st["mean_diff"] / (cost_units / 1000.0) if cost_units else 0.0
        second_order = st["mean_diff"] - frozen_st["mean_diff"]
        passed = (st["mean_diff"] >= E.SESOI and st["ci95"][0] > 0
                  and st["mde80"] <= E.SESOI
                  and st_ret["mean_diff"] >= -E.RETENTION_TOL
                  and st_unf["mean_diff"] >= -E.RETENTION_TOL
                  and gain_per_1k >= E.COST_PER_1000_MIN)
        if passed:
            parent = cand
        rungs.append({
            "rung": rung, "block": block_name, "families": list(families),
            "limitation": limitation, "parent_generation": rung - 1, "successor": rung if passed else rung - 1,
            "candidate_procedure": {"depth": proc[0], "features": proc[1], "actions": proc[2]},
            "val_score": round(val_score, 8),
            "target": st, "retention": st_ret, "unfamiliar": st_unf,
            "second_order_contribution": round(second_order, 8),
            "frozen_first_order": frozen_st, "cost_units": cost_units,
            "gain_per_1000": round(gain_per_1k, 8),
            "negative_transfer": round(min(st_ret["mean_diff"], st_unf["mean_diff"]), 8),
            "status": "EARNED" if passed else "UNEARNED",
            "reason": [] if passed else [
                x for x, c in (
                    ("target_gain_below_sesoi", st["mean_diff"] < E.SESOI),
                    ("target_ci_includes_zero", st["ci95"][0] <= 0),
                    ("underpowered", st["mde80"] > E.SESOI),
                    ("retention_loss", st_ret["mean_diff"] < -E.RETENTION_TOL),
                    ("unfamiliar_loss", st_unf["mean_diff"] < -E.RETENTION_TOL),
                    ("cost_gate", gain_per_1k < E.COST_PER_1000_MIN)) if c],
            "seconds": round(time.time() - t0, 3),
        })
        print(f"rung {rung} {block_name} {rungs[-1]['status']} gain={st['mean_diff']:+.4f} "
              f"ci={st['ci95'][0]:+.4f}..{st['ci95'][1]:+.4f} ret={st_ret['mean_diff']:+.4f} "
              f"unf={st_unf['mean_diff']:+.4f} so={second_order:+.4f}", flush=True)
    return rungs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rungs", type=int, default=100)
    ap.add_argument("--seed", default="ksr69")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    base = baseline_audit()
    t0 = time.time()
    rows = run_campaign(a.rungs, a.seed)
    elapsed = time.time() - t0
    earned = [r for r in rows if r["status"] == "EARNED"]
    failed = [r for r in rows if r["status"] != "EARNED"]
    summary = {
        "schema": "cain42.ksr69.campaign.v1",
        "generated_at": now(),
        "status_line": STATUS,
        "baseline": base,
        "rungs_total": a.rungs,
        "rungs_earned": len(earned),
        "rungs_unearned": len(failed),
        "earned_rungs": [r["rung"] for r in earned],
        "failed_rungs": [r["rung"] for r in failed],
        "gross_gain": round(sum(r["target"]["mean_diff"] for r in earned), 8),
        "cost_units": sum(r["cost_units"] for r in rows),
        "net_gain": round(sum(r["target"]["mean_diff"] for r in earned), 8),
        "second_order_mean": round(statistics.mean(r["second_order_contribution"] for r in rows), 8),
        "transfer_mean": round(statistics.mean(r["unfamiliar"]["mean_diff"] for r in rows), 8),
        "negative_transfer_events": [r["rung"] for r in rows if r["negative_transfer"] < -E.RETENTION_TOL],
        "wall_clock_s": round(elapsed, 2),
        "rows": rows,
    }
    write_json("campaign.json", summary)
    write_json("rung_registry.json", {"schema": "cain42.ksr69.rung_registry.v1",
                                      "status_line": STATUS,
                                      "rungs_1_100": "KSR-68 controlled curriculum (preserved)",
                                      "rungs_101_200": rows,
                                      "earned": len(earned), "attempted": len(rows)})
    write_jsonl("rung_results.jsonl", rows)
    write_csv("rung_results.csv", rows,
              ["rung", "block", "status", "val_score", "second_order_contribution",
               "cost_units", "gain_per_1000", "negative_transfer", "seconds"])
    print(json.dumps({"earned": len(earned), "attempted": len(rows),
                      "earned_rungs": [r["rung"] for r in earned],
                      "wall_clock_s": round(elapsed, 2)}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
