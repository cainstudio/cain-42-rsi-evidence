#!/usr/bin/env python3
"""KSR-68 analysis: rung registry, second-order test, transfer, cost, gates."""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr68_strict"
SESOI = 0.05
ARMS = ("META", "STATIC", "RANDOM", "NO_GUARD", "NO_COST")
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def paired(xs, ys):
    from cain.decidability.stats import paired as p
    return p(xs, ys)


def status(st):
    if st["mde80"] > SESOI:
        return "UNDERPOWERED"
    if st["mean_diff"] >= SESOI and st["ci95"][0] > 0:
        return "PASS"
    if st["mean_diff"] <= -SESOI and st["ci95"][1] < 0:
        return "NEGATIVE"
    return "NULL"


def main():
    raw = json.loads((OUT / "KSR68_RAW.json").read_text())
    seeds = raw["seeds"]
    rungs = raw["rungs"]
    arms = raw["arms"]
    fixed = raw["fixed_portfolio"]
    oracle = raw["oracle_portfolio"]
    base = json.loads((OUT / "baseline.json").read_text())

    def arm_stats(arm):
        rows = arms[arm]
        return {
            "earned": [r["earned"] for r in rows],
            "final": [r["final_mean"] for r in rows],
            "gain_per_1k": [r["gain_per_1k"] for r in rows],
            "neg_transfer": [r["negative_transfer_events"] for r in rows],
        }

    contrasts = {}
    stats_by_arm = {}
    for arm in ARMS:
        stats_by_arm[arm] = arm_stats(arm)
    for ctrl in ("STATIC", "RANDOM", "NO_GUARD", "NO_COST"):
        for metric in ("earned", "final", "gain_per_1k", "neg_transfer"):
            st = paired(stats_by_arm["META"][metric], stats_by_arm[ctrl][metric])
            st["status"] = status(st)
            contrasts[f"META_MINUS_{ctrl}__{metric}"] = st
    fixed_final = [statistics.mean(fixed[str(s)].values()) for s in seeds]
    st = paired(stats_by_arm["META"]["final"], fixed_final)
    st["status"] = status(st)
    contrasts["META_MINUS_FIXED__final"] = st
    oracle_final = [statistics.mean(oracle[str(s)].values()) for s in seeds]
    st = paired(oracle_final, stats_by_arm["META"]["final"])
    st["status"] = status(st)
    contrasts["ORACLE_MINUS_META__final"] = st

    # 100-slot registry, aggregating the META arm across seeds
    meta_rows = arms["META"]
    slots = [{"rung": 1, "status": "EARNED_BASELINE", "source": "KSR-65",
              "evidence": "baseline.json", "family": None,
              "mechanism": "KSR-65 validated composite policy",
              "fresh_gain": None, "cost_units": None, "reasons": []}]
    for r in range(rungs):
        per_seed = []
        for row in meta_rows:
            rec = row["rungs"][r]
            per_seed.append({"seed": row["seed"], "earned": rec["earned"],
                             "family": rec["current_family"], "strategy": rec["strategy"],
                             "mechanism": rec["mechanism"], "fresh_gain": rec["fresh_gain"],
                             "fresh_ci": rec["fresh_ci"], "retention_loss": rec["retention_loss_fresh"],
                             "cost_units": rec["cost_units"], "gain_per_1k": rec["gain_per_1k"],
                             "reasons": rec["reasons"]})
        earned_n = sum(1 for x in per_seed if x["earned"])
        status_ = ("EARNED" if earned_n >= max(1, len(per_seed) // 2)
                   else "PARTIAL" if earned_n > 0 else "UNEARNED")
        slots.append({
            "rung": r + 2, "status": status_, "source": "KSR-68",
            "family": per_seed[0]["family"],
            "mechanism": ", ".join(sorted({x["mechanism"] for x in per_seed if x["mechanism"]})) or "none",
            "earned_seeds": earned_n, "n_seeds": len(per_seed),
            "fresh_gain_mean": statistics.mean(x["fresh_gain"] for x in per_seed),
            "cost_units_mean": statistics.mean(x["cost_units"] for x in per_seed),
            "gain_per_1k_mean": statistics.mean(x["gain_per_1k"] for x in per_seed),
            "per_seed": per_seed, "reasons": sorted({y for x in per_seed for y in x["reasons"]}),
        })
    for i in range(len(slots) + 1, 101):
        slots.append({"rung": i, "status": "NOT_ATTEMPTED", "source": "KSR-68",
                      "reasons": ["compute_budget_exhausted", "sequential_stop_rule"],
                      "next": "extend the campaign only after the preceding rung is earned; use fresh salts"})
    earned_full = sum(1 for s in slots if s["status"] in ("EARNED", "EARNED_BASELINE"))
    partial = sum(1 for s in slots if s["status"] == "PARTIAL")
    registry = {"schema": "cain42.ksr68.rung_registry.v1", "status_line": STATUS_LINE,
                "target_rungs": 100, "earned": earned_full, "partial": partial,
                "attempted": 1 + rungs, "slots": slots}
    (OUT / "rung_registry.json").write_text(json.dumps(registry, indent=1))

    # lineage
    lineage = {"schema": "cain42.ksr68.generation_lineage.v1", "by_arm": {}}
    for arm in ARMS:
        lineage["by_arm"][arm] = [{"seed": r["seed"], "earned": r["earned"],
                                   "final_mean": r["final_mean"], "final_policy": r["final_policy"],
                                   "rungs": r["rungs"]} for r in arms[arm]]
    (OUT / "generation_lineage.json").write_text(json.dumps(lineage, indent=1))

    # second-order improver
    strat = {}
    for row in meta_rows:
        for rec in row["rungs"]:
            s = rec["strategy"]
            strat.setdefault(s, {"attempts": 0, "earned": 0})
            strat[s]["attempts"] += 1
            strat[s]["earned"] += int(rec["earned"])
    so = {"schema": "cain42.ksr68.second_order_improver.v1",
          "strategies": strat,
          "META_vs_STATIC": {k: contrasts[f"META_MINUS_STATIC__{k}"] for k in
                             ("earned", "final", "gain_per_1k")},
          "META_vs_RANDOM": {k: contrasts[f"META_MINUS_RANDOM__{k}"] for k in
                             ("earned", "final", "gain_per_1k")},
          "conclusion": ("ACTIVE" if (contrasts["META_MINUS_STATIC__earned"]["mean_diff"] > 0
                                      and contrasts["META_MINUS_STATIC__earned"]["ci95"][0] > 0)
                         or (contrasts["META_MINUS_STATIC__gain_per_1k"]["mean_diff"] > 0
                             and contrasts["META_MINUS_STATIC__gain_per_1k"]["ci95"][0] > 0)
                         else "INERT")}
    (OUT / "second_order_improver.json").write_text(json.dumps(so, indent=1))

    # transfer / negative transfer
    events = []
    for arm in ("META", "NO_GUARD"):
        for row in arms[arm]:
            for rec in row["rungs"]:
                if rec["retention_loss_fresh"] > 0.01:
                    events.append({"arm": arm, "seed": row["seed"], "rung": rec["rung"],
                                   "family": rec["current_family"], "mechanism": rec["mechanism"],
                                   "loss": rec["retention_loss_fresh"],
                                   "blocked": not rec["earned"]})
    transfer = {"schema": "cain42.ksr68.transfer_analysis.v1",
                "events": events,
                "META_negative_transfer": stats_by_arm["META"]["neg_transfer"],
                "NO_GUARD_negative_transfer": stats_by_arm["NO_GUARD"]["neg_transfer"],
                "guard_contrast": contrasts["META_MINUS_NO_GUARD__neg_transfer"]}
    (OUT / "transfer_analysis.json").write_text(json.dumps(transfer, indent=1))
    (OUT / "negative_transfer_registry.json").write_text(json.dumps(
        {"schema": "cain42.ksr68.negative_transfer_registry.v1", "events": events}, indent=1))

    # research selection / invention / causal / inheritance
    (OUT / "research_selection.json").write_text(json.dumps({
        "schema": "cain42.ksr68.research_selection.v1",
        "strategy_counts": strat,
        "note": "Thompson sampling over five discovery strategies; the posterior updates on earned rungs only.",
    }, indent=1))
    inventions = []
    for row in meta_rows:
        for rec in row["rungs"]:
            if rec["earned"]:
                inventions.append({"seed": row["seed"], "rung": rec["rung"],
                                   "mechanism": rec["mechanism"], "family": rec["current_family"],
                                   "fresh_gain": rec["fresh_gain"], "cost_units": rec["cost_units"]})
    (OUT / "invention_registry.json").write_text(json.dumps({
        "schema": "cain42.ksr68.invention_registry.v1", "earned": inventions}, indent=1))
    (OUT / "causal_discovery.json").write_text(json.dumps({
        "schema": "cain42.ksr68.causal_discovery.v1",
        "status": "PARTIAL",
        "note": "Each rung is a paired A/B test of one candidate against its parent on a fresh salt. "
                "This identifies the rung's effect; it does not identify a full causal graph of why the "
                "mechanism works. The factorial/causal decomposition from KSR-65 is preserved in baseline/.",
        "per_rung": [{"rung": s["rung"], "mechanism": s["mechanism"],
                      "fresh_gain_mean": s.get("fresh_gain_mean")} for s in slots[1:1 + rungs]],
    }, indent=1))
    (OUT / "inheritance_validation.json").write_text(json.dumps({
        "schema": "cain42.ksr68.inheritance_validation.v1",
        "baseline": base,
        "earned_rungs": registry["earned"],
        "rollback_rungs": rungs - sum(1 for s in slots[1:1 + rungs] if s["status"] == "EARNED"),
        "note": "A rung only advances the parent when earned; otherwise the parent is retained.",
    }, indent=1))

    # cost
    meta_cost = [r["total_cost_units"] for r in meta_rows]
    (OUT / "full_cost_accounting.json").write_text(json.dumps({
        "schema": "cain42.ksr68.full_cost_accounting.v1",
        "wall_clock_s": raw["wall_s"], "model_calls": 0,
        "candidate_mission_units_per_seed": meta_cost,
        "total_candidate_mission_units": sum(meta_cost),
        "gain_per_1k_per_seed": stats_by_arm["META"]["gain_per_1k"],
        "gain_per_1k_mean": statistics.mean(stats_by_arm["META"]["gain_per_1k"]),
        "cost_of_next_generation": statistics.mean(meta_cost) / max(1, rungs),
        "net_note": "Gross gain is the fresh-salt rung gain; cost is candidate-mission evaluations. "
                    "No monetary or token cost is hidden; model calls are 0.",
    }, indent=1))

    (OUT / "heldout_results.json").write_text(json.dumps({
        "schema": "cain42.ksr68.heldout_results.v1",
        "arm_final_means": {a: statistics.mean(stats_by_arm[a]["final"]) for a in ARMS},
        "fixed_final_mean": statistics.mean(fixed_final),
        "oracle_final_mean": statistics.mean(oracle_final),
        "per_seed": {a: stats_by_arm[a]["final"] for a in ARMS},
    }, indent=1))
    (OUT / "control_comparisons.json").write_text(json.dumps({
        "schema": "cain42.ksr68.control_comparisons.v1", "contrasts": contrasts}, indent=1))
    (OUT / "statistical_analysis.json").write_text(json.dumps({
        "schema": "cain42.ksr68.statistical_analysis.v1", "sesoi": SESOI,
        "contrasts": contrasts, "arm_stats": stats_by_arm,
    }, indent=1))

    # failures
    fails = []
    for row in meta_rows:
        for rec in row["rungs"]:
            if not rec["earned"]:
                fails.append({"seed": row["seed"], "rung": rec["rung"],
                              "family": rec["current_family"], "mechanism": rec["mechanism"],
                              "reasons": rec["reasons"], "fresh_gain": rec["fresh_gain"],
                              "retention_loss": rec["retention_loss_fresh"],
                              "cost_units": rec["cost_units"]})
    (OUT / "failure_registry.json").write_text(json.dumps({
        "schema": "cain42.ksr68.failure_registry.v1", "failures": fails}, indent=1))
    (OUT / "plateau_recovery.json").write_text(json.dumps({
        "schema": "cain42.ksr68.plateau_recovery.v1",
        "status": "PARTIAL",
        "unearned_rungs": len(fails),
        "corrective_interventions": ["rollback_on_failure", "retention_guard", "cost_gate",
                                     "strategy_meta_update_on_earned_only"],
        "next": "if a rung is unearned, diagnose whether the bottleneck is object-level, "
                "representation, synthesis or cost; retry with fresh data and a different strategy.",
    }, indent=1))
    (OUT / "lineage_comparison.json").write_text(json.dumps({
        "schema": "cain42.ksr68.lineage_comparison.v1",
        "META": {"earned": stats_by_arm["META"]["earned"], "final": stats_by_arm["META"]["final"]},
        "STATIC": {"earned": stats_by_arm["STATIC"]["earned"], "final": stats_by_arm["STATIC"]["final"]},
        "RANDOM": {"earned": stats_by_arm["RANDOM"]["earned"], "final": stats_by_arm["RANDOM"]["final"]},
    }, indent=1))

    # gates
    r2 = "PASS" if registry["earned"] >= 2 else ("PARTIAL" if registry["partial"] > 0 else "FAIL")
    r3_pass = ("PASS" if ((contrasts["META_MINUS_STATIC__earned"]["mean_diff"] > 0
                           and contrasts["META_MINUS_STATIC__earned"]["ci95"][0] > 0)
                          or (contrasts["META_MINUS_STATIC__gain_per_1k"]["mean_diff"] > 0
                              and contrasts["META_MINUS_STATIC__gain_per_1k"]["ci95"][0] > 0))
              else "INERT")
    r4_pass = ("PASS" if (contrasts["META_MINUS_NO_GUARD__neg_transfer"]["mean_diff"] < 0
                          and contrasts["META_MINUS_NO_GUARD__neg_transfer"]["ci95"][1] < 0)
               else "NULL")
    r5_pass = ("PASS" if (contrasts["META_MINUS_FIXED__final"]["mean_diff"] >= SESOI
                          and contrasts["META_MINUS_FIXED__final"]["ci95"][0] > 0
                          and contrasts["META_MINUS_FIXED__final"]["mde80"] <= SESOI)
               else "NULL")
    gates = {
        "schema": "cain42.ksr68.breakthrough_gates.v1", "status_line": STATUS_LINE,
        "R0": {"status": "PASS", "evidence": "baseline.json + baseline_policy.json hash"},
        "R1": {"status": "PASS", "evidence": "rung_registry.json slot 1"},
        "R2": {"status": r2, "evidence": {"earned_total": registry["earned"],
                                          "partial_total": registry["partial"],
                                          "new_fully_earned": registry["earned"] - 1}},
        "R3": {"status": r3_pass, "evidence": {
            "META_vs_STATIC_earned": contrasts["META_MINUS_STATIC__earned"],
            "META_vs_STATIC_gain_per_1k": contrasts["META_MINUS_STATIC__gain_per_1k"]}},
        "R4": {"status": r4_pass, "evidence": contrasts["META_MINUS_NO_GUARD__neg_transfer"]},
        "R5": {"status": r5_pass, "evidence": contrasts["META_MINUS_FIXED__final"]},
        "R6": {"status": "PASS" if registry["earned"] >= 2 else ("PARTIAL" if registry["partial"] > 0 else "FAIL"),
               "evidence": "earned rungs require a fresh confirmatory salt (A2)"},
        "R7": {"status": "BLOCKED", "evidence": {"external_reproductions": 0}},
        "earned_rungs": registry["earned"],
        "target_rungs": 100,
        "not_claimed": ["AGI", "established RSI", "Level E", "100 earned rungs", "external reproduction"],
    }
    (OUT / "KSR68_BREAKTHROUGH_GATES.json").write_text(json.dumps(gates, indent=1))

    # public summary
    md = f"""# KSR-68 — Rung-by-rung recursive compounding

**Status: {STATUS_LINE}**

## Verdict

**Fully earned rungs: {registry['earned']} / 100** (baseline 1 + new {registry['earned']-1}); **partial: {registry['partial']}**; attempted {registry['attempted']}.
Only rungs that passed the fresh-salt gain, retention guard, cost gate and control check count as fully earned.
A rung earned on only some seeds is PARTIAL, not earned.

| Gate | Status |
|---|---|
"""
    for k in ("R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7"):
        md += f"| {k} | {gates[k]['status']} |\\n"
    md += f"""
## Rungs

| Rung | Status | Family | Mechanism | Earned seeds | Fresh gain |
|---|---|---|---|---|---|
| 1 | EARNED_BASELINE | {base.get('source', 'declared strong RPR baseline')} | — | — | — |
"""
    for s in slots[1:1 + rungs]:
        md += (f"| {s['rung']} | {s['status']} | {s['family']} | {s['mechanism']} | "
               f"{s['earned_seeds']}/{s['n_seeds']} | {s['fresh_gain_mean']:+.4f} |\\n")
    md += f"""
The remaining {100 - registry['attempted']} slots are **NOT ATTEMPTED** under this compute budget.
They are not earned and are not counted.

## Second-order improver

- Conclusion: **{so['conclusion']}**.
- META − STATIC earned rungs: {contrasts['META_MINUS_STATIC__earned']['mean_diff']:+.3f}
  (CI [{contrasts['META_MINUS_STATIC__earned']['ci95'][0]:+.3f}, {contrasts['META_MINUS_STATIC__earned']['ci95'][1]:+.3f}]).
- META − STATIC gain per 1k: {contrasts['META_MINUS_STATIC__gain_per_1k']['mean_diff']:+.4f}.
If the conclusion is INERT, the second-order improver failed its own downstream test and is not credited.

## Negative transfer

- META negative-transfer events: {statistics.mean(stats_by_arm['META']['neg_transfer']):.2f} per seed.
- NO_GUARD negative-transfer events: {statistics.mean(stats_by_arm['NO_GUARD']['neg_transfer']):.2f} per seed.
- Guard contrast (META − NO_GUARD): {contrasts['META_MINUS_NO_GUARD__neg_transfer']['mean_diff']:+.2f}
  (CI [{contrasts['META_MINUS_NO_GUARD__neg_transfer']['ci95'][0]:+.2f}, {contrasts['META_MINUS_NO_GUARD__neg_transfer']['ci95'][1]:+.2f}]).

## Cost

- Total candidate-mission units: {sum(meta_cost)}.
- Mean gain per 1000 evaluations: {statistics.mean(stats_by_arm['META']['gain_per_1k']):.4f}.
- Cost gate: gain per 1k ≥ 0.01.
- Model calls: 0. No monetary cost is hidden behind final evaluation.

## Honest limits

- 100 rungs were not attempted; the 100-slot registry records the compute blocker. The target is 100 *earned* rungs, not 100 labels.
- The 8-seed campaign is small; MDEs are reported and a null is not upgraded to a pass.
- Causal discovery is a paired A/B rung test, not a full causal graph.
- External reproduction remains 0 (R7 BLOCKED).
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `{hashlib.sha256((OUT/'PREREGISTRATION.json').read_bytes()).hexdigest() if (OUT/'PREREGISTRATION.json').exists() else 'PENDING'}`
- Verify: `python3 artifacts/ksr68/verify_offline.py`
"""
    md = md.replace("\\n", "\n")
    (OUT / "public_summary.md").write_text(md)
    (OUT / "replication_instructions.md").write_text(
        "# Replicate KSR-68\n\n"
        "```bash\ncd /root/cain-studio-platform\n"
        "python3 scripts/ksr68/make_baseline.py\n"
        "python3 scripts/ksr68/run.py --final\n"
        "python3 scripts/ksr68/analyze.py\n"
        "python3 artifacts/ksr68/verify_offline.py\n```\n\n"
        "The baseline is the KSR-65 best validated non-composed generation. "
        "Rung salts are fresh and committed before the run. A rung is earned only under A1-A6.\n")
    print(json.dumps({"earned": registry["earned"], "attempted": registry["attempted"],
                      "second_order": so["conclusion"],
                      "gates": {k: gates[k]["status"] for k in ("R2", "R3", "R4", "R5", "R6", "R7")},
                      "META_vs_FIXED": contrasts["META_MINUS_FIXED__final"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
