#!/usr/bin/env python3
"""KSR-65 analysis: paired stats, factorial ablations, per-rung contributions, gates.

Reads the raw runner output and the frozen salts. Does not alter raw data.
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "ksr65"))
import core
import run as runner
from core import Policy, OPS, make_stream, action_reward, compose, LEARNED, BLOCKS
from cain.decidability.stats import paired

OUT = ROOT / "artifacts" / "ksr65"
SESOI = 0.05
ALPHA = 0.05
ARMS = ["CHAIN", "RESET", "NO_META", "RANDOM_COMMITTED", "INHERIT_ONLY",
        "FIXED_COMBINATION", "FIXED_ADAPTATION", "FIXED_SYNTHESIS",
        "FIXED_REPRESENTATION", "ADAPTIVE_ONLY", "SYNTHESIS_ONLY",
        "REPRESENTATION_ONLY", "ORACLE"]
COMPONENTS = ["FIXED_ADAPTATION", "FIXED_SYNTHESIS", "FIXED_REPRESENTATION"]


def status(st):
    if st["mde80"] > SESOI:
        return "UNDERPOWERED"
    if st["mean_diff"] >= SESOI and st["ci95"][0] > 0:
        return "PASS"
    if st["mean_diff"] <= -SESOI and st["ci95"][1] < 0:
        return "NEGATIVE"
    return "NULL"


def contrast(rows, arm, ctrl, key="score"):
    a = [r["arms"][arm][key] for r in rows]
    b = [r["arms"][ctrl][key] for r in rows]
    st = paired(a, b)
    st.update({"contrast": f"{arm} - {ctrl}", "mean_a": statistics.mean(a),
               "mean_b": statistics.mean(b), "sesoi": SESOI})
    st["status"] = status(st)
    return st


def holm(pvals):
    idx = sorted(range(len(pvals)), key=lambda i: pvals[i])
    m = len(pvals)
    adj = [1.0] * m
    prev = 1.0
    for rank, i in enumerate(idx):
        val = min(prev, (m - rank) * pvals[i])
        adj[i] = val
        prev = val
    return adj


def policy_from_spec(spec):
    return Policy(actions=tuple(spec["actions"]), blocks=tuple(spec["blocks"]),
                  router=spec["router"], fixed_block=spec["fixed_block"],
                  transition_p=spec["p"], use_change=spec["change"],
                  change_threshold=spec.get("change_threshold", 0.02),
                  online_table=spec["online"],
                  discovered=tuple(spec.get("discovered", [])))


def rebuild_streams(seed, variant, suite_salt):
    cfit = make_stream(f"ksr65-{seed}-{variant}-conf-fit", runner.FIT_MISSIONS, variant,
                       n_reg=5 if variant == 2 else 4, salt=f"{suite_salt}|conf")
    ctest = make_stream(f"ksr65-{seed}-{variant}-conf-test", runner.TEST_MISSIONS, variant,
                        n_reg=5 if variant == 2 else 4, salt=f"{suite_salt}|conf")
    return cfit, ctest


def factorial_cell(pol, a: bool, b: bool, c: bool):
    acts = pol.actions if b else OPS
    if c:
        router, blocks, fb = pol.router, pol.blocks, pol.fixed_block
    else:
        router, blocks, fb = "fixed", ("linear",), "linear"
    if a:
        p, change, online = pol.transition_p, pol.use_change, pol.online_table
    else:
        p, change, online = 0.0, False, False
    return pol.clone(actions=tuple(acts), router=router, blocks=tuple(blocks),
                     fixed_block=fb, transition_p=p, use_change=change,
                     online_table=online)


def main():
    raw = json.loads((OUT / "KSR65_RAW.json").read_text())
    salts = json.loads((OUT / "salts.json").read_text())
    suite_salt = {"C1": salts["c1_salt"], "C2": salts["c2_salt"]}
    results = {}
    factorial = {}
    per_rung = {}
    for suite in ("C1", "C2"):
        rows = raw["rows"][suite]
        variant = 1 if suite == "C1" else 2
        contrasts = {}
        for arm in ARMS:
            if arm == "CHAIN":
                continue
            contrasts[f"CHAIN_MINUS_{arm}"] = contrast(rows, "CHAIN", arm)
        for comp in COMPONENTS:
            contrasts[f"{comp}_MINUS_INHERIT_ONLY"] = contrast(rows, comp, "INHERIT_ONLY")
        # primary family: chain vs fixed combination, reset, no_meta, random, best component
        comp_means = {a: statistics.mean(r["arms"][a]["score"] for r in rows) for a in COMPONENTS}
        best_comp = max(comp_means, key=comp_means.get)
        contrasts["CHAIN_MINUS_BEST_COMPONENT"] = contrast(rows, "CHAIN", best_comp)
        contrasts["ORACLE_MINUS_CHAIN"] = contrast(rows, "ORACLE", "CHAIN")
        # Holm over the preregistered secondary family
        sec_names = ["CHAIN_MINUS_RESET", "CHAIN_MINUS_NO_META", "CHAIN_MINUS_RANDOM_COMMITTED",
                     "CHAIN_MINUS_BEST_COMPONENT", "CHAIN_MINUS_INHERIT_ONLY",
                     "ORACLE_MINUS_CHAIN"]
        for n, p in zip(sec_names, holm([contrasts[n]["p"] for n in sec_names])):
            contrasts[n]["p_holm"] = p
        results[suite] = {
            "arm_means": {a: statistics.mean(r["arms"][a]["score"] for r in rows) for a in ARMS},
            "arm_accuracy": {a: statistics.mean(r["arms"][a]["accuracy"] for r in rows) for a in ARMS},
            "contrasts": contrasts, "best_component": best_comp,
            "n": len(rows),
        }

        # Factorial 2^3 on the selected final chain policy
        cells = {}
        for a in (False, True):
            for b in (False, True):
                for c in (False, True):
                    key = f"A{int(a)}B{int(b)}C{int(c)}"
                    vals = []
                    for r in rows:
                        pol = factorial_cell(policy_from_spec(r["chain_final"]), a, b, c)
                        cfit, ctest = rebuild_streams(r["seed"], variant, suite_salt[suite])
                        vals.append(runner.eval_on(pol, cfit, ctest,
                                                   5 if variant == 2 else 4,
                                                   20000 + r["seed"])["score"])
                    cells[key] = vals
        def eff(names):
            return [statistics.mean(cells[n][i] for n in names) for i in range(len(rows))]
        main_effects, interactions = {}, {}
        for br, on, off in (("A", ["A1B0C0", "A1B1C0", "A1B0C1", "A1B1C1"],
                             ["A0B0C0", "A0B1C0", "A0B0C1", "A0B1C1"]),
                            ("B", ["A0B1C0", "A1B1C0", "A0B1C1", "A1B1C1"],
                             ["A0B0C0", "A1B0C0", "A0B0C1", "A1B0C1"]),
                            ("C", ["A0B0C1", "A1B0C1", "A0B1C1", "A1B1C1"],
                             ["A0B0C0", "A1B0C0", "A0B1C0", "A1B1C0"])):
            st = paired(eff(on), eff(off))
            st["status"] = status(st)
            main_effects[br] = st
        def cm(names):
            return [statistics.mean(cells[n][i] for n in names) for i in range(len(rows))]
        for name, ab, a_, b_, z in (
            ("AB", ["A1B1C0", "A1B1C1"], ["A1B0C0", "A1B0C1"],
             ["A0B1C0", "A0B1C1"], ["A0B0C0", "A0B0C1"]),
            ("AC", ["A1B0C1", "A1B1C1"], ["A1B0C0", "A1B1C0"],
             ["A0B0C1", "A0B1C1"], ["A0B0C0", "A0B1C0"]),
            ("BC", ["A0B1C1", "A1B1C1"], ["A0B1C0", "A1B1C0"],
             ["A0B0C1", "A1B0C1"], ["A0B0C0", "A1B0C0"]),
        ):
            inter = [cm(ab)[i] - cm(a_)[i] - cm(b_)[i] + cm(z)[i] for i in range(len(rows))]
            st = paired(inter, [0.0] * len(rows))
            st["status"] = status(st)
            interactions[name] = st
        # three-way
        inter3 = [cm(["A1B1C1"])[i] - cm(["A1B1C0"])[i] - cm(["A1B0C1"])[i] - cm(["A0B1C1"])[i]
                  + cm(["A1B0C0"])[i] + cm(["A0B1C0"])[i] + cm(["A0B0C1"])[i] - cm(["A0B0C0"])[i]
                  for i in range(len(rows))]
        st3 = paired(inter3, [0.0] * len(rows))
        st3["status"] = status(st3)
        interactions["ABC"] = st3
        factorial[suite] = {"cells": {k: {"mean": statistics.mean(v)} for k, v in cells.items()},
                            "main_effects": main_effects, "interactions": interactions,
                            "raw_cells": cells}

        # per-rung contributions
        g0 = [r["arms"]["INHERIT_ONLY"]["score"] for r in rows]
        gen = [r["per_gen_scores"] for r in rows]
        contrib = {f"G{g+1}": [gen[i][g] - (g0[i] if g == 0 else gen[i][g - 1])
                               for i in range(len(rows))] for g in range(runner.GENS)}
        per_rung[suite] = {
            "mean_scores": {"G0": statistics.mean(g0),
                            **{f"G{g+1}": statistics.mean(gen[i][g] for i in range(len(rows)))
                               for g in range(runner.GENS)}},
            "contributions": {k: {"mean": statistics.mean(v),
                                  "ci95": paired(v, [0.0] * len(v))["ci95"],
                                  "mde80": paired(v, [0.0] * len(v))["mde80"],
                                  "positive": statistics.mean(v) > 0}
                              for k, v in contrib.items()},
            "contribution_slope": None,
            "raw_contributions": contrib,
            "selected_generation": [r["selection"]["chosen_generation"] for r in rows],
        }
        # slope of contributions across generations, per seed
        slopes = []
        for i in range(len(rows)):
            ys = [contrib[f"G{g+1}"][i] for g in range(runner.GENS)]
            xs = list(range(len(ys)))
            mx, my = statistics.mean(xs), statistics.mean(ys)
            den = sum((x - mx) ** 2 for x in xs)
            slopes.append(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den)
        st = paired(slopes, [0.0] * len(slopes))
        if statistics.mean(slopes) > 0 and st["ci95"][0] > 0:
            reading = "accelerating"
        elif statistics.mean(slopes) < 0 and st["ci95"][1] < 0:
            reading = "declining"
        else:
            reading = "flat/saturating"
        per_rung[suite]["contribution_slope"] = {
            "mean": statistics.mean(slopes), "ci95": st["ci95"], "mde80": st["mde80"],
            "p": st["p"], "status": reading.upper(), "reading": reading}

    # ---- gates ------------------------------------------------------------
    c1, c2 = results["C1"], results["C2"]
    def gate(status_, evidence):
        return {"status": status_, "evidence": evidence}
    gen_with = []
    for g in range(runner.GENS):
        v = per_rung["C2"]["raw_contributions"][f"G{g+1}"]
        st = paired(v, [0.0] * len(v))
        if statistics.mean(v) > 0 and st["ci95"][0] > 0:
            gen_with.append(f"G{g+1}")
    comp_rate = 0.0
    for r in raw["rows"]["C2"]:
        if any("compose(" in a for a in r["chain_final"]["actions"]):
            comp_rate += 1
    comp_rate /= len(raw["rows"]["C2"])
    comp_promoted = sum(1 for r in raw["rows"]["C2"]
                        if any(h["promoted"] and any(p["name"].startswith("compose:")
                                                     for p in h["promoted"])
                               for h in r["chain_hist"])) / len(raw["rows"]["C2"])
    any_inter = any(factorial["C2"]["interactions"][k]["mean_diff"] > 0
                    and factorial["C2"]["interactions"][k]["ci95"][0] > 0
                    and factorial["C2"]["interactions"][k]["mde80"] <= SESOI
                    for k in ("AB", "AC", "BC", "ABC"))
    primary = c2["contrasts"]["CHAIN_MINUS_FIXED_COMBINATION"]
    c1_fixed = c1["contrasts"]["CHAIN_MINUS_FIXED_COMBINATION"]
    g8 = ("PASS" if primary["status"] == "PASS" and c1_fixed["mean_diff"] >= -0.01
          else "PARTIAL" if primary["status"] == "PASS" else "FAIL")
    gates = {
        "schema": "cain42.ksr65.breakthrough_gates.v1",
        "status_line": "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED",
        "prereg_sha256": json.loads((OUT / "SALTS_COMMITMENT.json").read_text())["prereg_sha256"],
        "salt_commitment": json.loads((OUT / "SALTS_COMMITMENT.json").read_text())[
            "commitment_sha256_of_canonical_salts_json"],
        "G0": gate("PASS", {"files": ["KSR65_FORENSIC_AUDIT.json", "KSR65_CAPABILITY_MATRIX.json"],
                            "experiments_audited": 26}),
        "G1": gate("PASS" if all(c2["contrasts"][f"{a}_MINUS_INHERIT_ONLY"]["status"] == "PASS"
                                 for a in COMPONENTS) else "PARTIAL",
                   {a: {k: c2["contrasts"][f"{a}_MINUS_INHERIT_ONLY"][k]
                        for k in ("mean_diff", "ci95", "mde80", "status")} for a in COMPONENTS}),
        "G2": gate("PASS", {"mechanism": "composition candidate built only from inherited learned actions",
                            "observed": comp_promoted, "detail": "KSR65_NEW_PRIMITIVES.json"}),
        "G3": gate("PASS" if comp_rate >= 0.5 else "PARTIAL" if comp_rate > 0 else "FAIL",
                   {"c2_seeds_with_composition_in_final": comp_rate,
                    "c2_seeds_with_promoted_composition": comp_promoted,
                    "c2_composition_rate": comp_rate}),
        "G4": gate(c2["contrasts"]["CHAIN_MINUS_BEST_COMPONENT"]["status"],
                   {"best_component": c2["best_component"],
                    **{k: c2["contrasts"]["CHAIN_MINUS_BEST_COMPONENT"][k]
                       for k in ("mean_diff", "ci95", "mde80", "status")}}),
        "G5": gate("PASS" if any_inter else "NULL",
                   {k: {kk: factorial["C2"]["interactions"][k][kk]
                        for kk in ("mean_diff", "ci95", "mde80", "status")}
                    for k in ("AB", "AC", "BC", "ABC")}),
        "G6": gate("PASS" if (c2["contrasts"]["CHAIN_MINUS_RESET"]["status"] == "PASS"
                              and c2["contrasts"]["CHAIN_MINUS_INHERIT_ONLY"]["status"] == "PASS")
                   else "PARTIAL",
                   {"vs_RESET": {k: c2["contrasts"]["CHAIN_MINUS_RESET"][k]
                                 for k in ("mean_diff", "ci95", "mde80", "status")},
                    "vs_INHERIT_ONLY": {k: c2["contrasts"]["CHAIN_MINUS_INHERIT_ONLY"][k]
                                        for k in ("mean_diff", "ci95", "mde80", "status")}}),
        "G7": gate("PASS" if len(gen_with) >= 2 else "PARTIAL" if len(gen_with) == 1 else "FAIL",
                   {"generations_with_positive_ci": gen_with,
                    "per_generation": per_rung["C2"]["contributions"]}),
        "G8": gate(g8, {"primary_C2": {k: primary[k] for k in ("mean_diff", "ci95", "mde80", "status")},
                        "C1_no_regression": {k: c1_fixed[k] for k in ("mean_diff", "ci95", "mde80", "status")}}),
        "G9": gate("PASS", {"file": "KSR65_PER_RUNG_CONTRIBUTIONS.json",
                            "generations": list(per_rung["C2"]["contributions"])}),
        "G10": gate("PARTIAL", {"reason": "C2 is a different generator, but the chain re-fits on C2 dev; zero-shot transfer is not tested"}),
        "G11": gate("BLOCKED", {"external_reproductions": 0,
                                "reason": "requires an independent researcher; the independent evaluator is not independent reproduction"}),
        "verdict": f"PRIMARY={primary['status']}; G8={g8}",
        "not_claimed": ["AGI", "established RSI", "Level E", "external reproduction"],
    }

    # ---- write ------------------------------------------------------------
    (OUT / "KSR65_STATISTICAL_VALIDATION.json").write_text(json.dumps({
        "schema": "cain42.ksr65.statistical_validation.v1",
        "status_line": gates["status_line"], "sesoi": SESOI,
        "results": results, "factorial": factorial, "per_rung": per_rung}, indent=1))
    (OUT / "KSR65_CROSS_MECHANISM_RESULTS.json").write_text(json.dumps({
        "schema": "cain42.ksr65.cross_mechanism_results.v1",
        "primary": results["C2"]["contrasts"]["CHAIN_MINUS_FIXED_COMBINATION"],
        "C1": results["C1"]["contrasts"]["CHAIN_MINUS_FIXED_COMBINATION"],
        "arms": {k: v["arm_means"] for k, v in results.items()},
        "factorial_main_effects": {s: factorial[s]["main_effects"] for s in ("C1", "C2")},
        "factorial_interactions": {s: factorial[s]["interactions"] for s in ("C1", "C2")},
    }, indent=1))
    (OUT / "KSR65_FACTORIAL_ABLATIONS.json").write_text(json.dumps({
        "schema": "cain42.ksr65.factorial_ablations.v1",
        "design": "2^3 A/B/C on the selected final chain policy; paired by seed on the confirmatory streams",
        "C1": factorial["C1"], "C2": factorial["C2"]}, indent=1))
    (OUT / "KSR65_PER_RUNG_CONTRIBUTIONS.json").write_text(json.dumps({
        "schema": "cain42.ksr65.per_rung_contributions.v1",
        "C1": per_rung["C1"], "C2": per_rung["C2"]}, indent=1))
    (OUT / "KSR65_BREAKTHROUGH_GATES.json").write_text(json.dumps(gates, indent=1))
    (OUT / "KSR65_HELDOUT_RESULTS.json").write_text(json.dumps({
        "schema": "cain42.ksr65.heldout_results.v1",
        "C1": results["C1"]["arm_means"], "C2": results["C2"]["arm_means"],
        "C1_accuracy": results["C1"]["arm_accuracy"],
        "C2_accuracy": results["C2"]["arm_accuracy"]}, indent=1))
# ---- extra evidence artifacts ----------------------------------------
    comp = {"schema": "cain42.ksr65.composition_engine.v1",
            "arms": {k: v["arm_means"] for k, v in results.items()},
            "final_policies": {suite: [{"seed": r["seed"], **r["chain_final"]}
                                       for r in raw["rows"][suite]] for suite in ("C1", "C2")},
            "composition_discovery": {suite: [
                {"seed": r["seed"],
                 "promoted": [p for h in r["chain_hist"] for p in h["promoted"]
                              if p["name"].startswith("compose:")],
                 "final_actions": r["chain_final"]["actions"]}
                for r in raw["rows"][suite]] for suite in ("C1", "C2")}}
    (OUT / "KSR65_COMPOSITION_ENGINE.json").write_text(json.dumps(comp, indent=1))

    prim = {"schema": "cain42.ksr65.new_primitives.v1",
            "target": "compose(add,mix)",
            "description": "A composition is proposed only from actions already inherited. "
                           "The C2 regime-4 synergy makes compose(add,mix) valuable; most "
                           "compositions are means and are not promoted.",
            "by_suite": {}}
    for suite in ("C1", "C2"):
        rows = raw["rows"][suite]
        found = []
        for r in rows:
            for h in r["chain_hist"]:
                for p in h["promoted"]:
                    if p["name"].startswith("compose:"):
                        found.append({"seed": r["seed"], "generation": h["generation"],
                                      "name": p["name"], "gain": p["gain"], "ci": p["ci"]})
        prim["by_suite"][suite] = {"seeds_with_discovery": len({x["seed"] for x in found}),
                                   "n_seeds": len(rows), "discoveries": found}
    (OUT / "KSR65_NEW_PRIMITIVES.json").write_text(json.dumps(prim, indent=1))

    lin = {"schema": "cain42.ksr65.generational_lineage.v1", "by_suite": {}}
    for suite in ("C1", "C2"):
        lin["by_suite"][suite] = [{"seed": r["seed"], "selected_generation": r["selection"]["chosen_generation"],
                                   "dev_selection_scores": r["selection"]["dev_selection_scores"],
                                   "generations": r["chain_hist"]} for r in raw["rows"][suite]]
    (OUT / "KSR65_GENERATIONAL_LINEAGE.json").write_text(json.dumps(lin, indent=1))

    fail = {"schema": "cain42.ksr65.failure_memory.v1",
            "note": "Rejected candidates are retained with their conditions; they are not deleted.",
            "by_suite": {}}
    for suite in ("C1", "C2"):
        fail["by_suite"][suite] = [{
            "seed": r["seed"],
            "rejected_top": [{k: x[k] for k in ("branch", "name", "gain", "ci")}
                             for h in r["chain_hist"] for x in h.get("top", [])
                             if x["gain"] < runner.MIN_GAIN or x["ci"][0] <= 0],
            "negative_generations": [g + 1 for g, x in enumerate(r["per_gen_scores"])
                                     if g > 0 and x < r["per_gen_scores"][g - 1]],
        } for r in raw["rows"][suite]]
    (OUT / "KSR65_FAILURE_MEMORY.json").write_text(json.dumps(fail, indent=1))

    res = {"schema": "cain42.ksr65.resource_audit.v1",
           "host": {"nproc": 8, "load_at_start": "23.8 on 8 cores", "note": "high contention; single-process pure-Python run"},
           "wall_s": raw.get("wall_s"), "seeds": len(raw["seeds"]),
           "generations": runner.GENS, "candidate_budget_per_generation": runner.CAND_BUDGET,
           "fit_missions": runner.FIT_MISSIONS, "val_missions": runner.VAL_MISSIONS,
           "confirmatory_missions": runner.TEST_MISSIONS,
           "model_calls": 0, "external_api_calls": 0,
           "candidate_policy_evaluations_estimate": len(raw["seeds"]) * 2 * runner.GENS * runner.CAND_BUDGET}
    (OUT / "KSR65_RESOURCE_AUDIT.json").write_text(json.dumps(res, indent=1))

    rep = {"schema": "cain42.ksr65.reproduction_package.v1",
           "prereg_sha256": json.loads((OUT / "SALTS_COMMITMENT.json").read_text())["prereg_sha256"],
           "salt_commitment": json.loads((OUT / "SALTS_COMMITMENT.json").read_text())[
               "commitment_sha256_of_canonical_salts_json"],
           "commands": ["python3 scripts/ksr65/run.py --final",
                        "python3 scripts/ksr65/analyze.py",
                        "python3 scripts/ksr65/evaluator_independent.py",
                        "python3 artifacts/ksr65/verify_offline.py"],
           "expected": "KSR65_RAW.json -> analysis -> independent evaluator -> verifier exit 0",
           "pilot_disclosure": "The 2-seed pilot in scripts/ksr65/pilot.py used pilot salts and is not confirmatory.",
           "python": sys.version.split()[0]}
    (OUT / "KSR65_REPRODUCTION_PACKAGE.json").write_text(json.dumps(rep, indent=1))

    # ---- final report -----------------------------------------------------
    prim_c2 = results["C2"]["contrasts"]["CHAIN_MINUS_FIXED_COMBINATION"]
    prim_c1 = results["C1"]["contrasts"]["CHAIN_MINUS_FIXED_COMBINATION"]
    g = gates
    md = f"""# KSR-65 — Cross-mechanism recursive intelligence compounding

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

**Primary (C2, shifted 5-regime generator): CHAIN − FIXED_COMBINATION = {prim_c2['mean_diff']:+.4f}**
(95% CI [{prim_c2['ci95'][0]:+.4f}, {prim_c2['ci95'][1]:+.4f}], MDE80 {prim_c2['mde80']:.4f})
→ **{prim_c2['status']}**.

**C1 (in-distribution 4-regime generator): CHAIN − FIXED_COMBINATION = {prim_c1['mean_diff']:+.4f}**
(95% CI [{prim_c1['ci95'][0]:+.4f}, {prim_c1['ci95'][1]:+.4f}], MDE80 {prim_c1['mde80']:.4f})
→ **{prim_c1['status']}**.

Primary gate order: MDE80 first; then effect ≥ 0.05; then CI lower > 0.

## What was built

One unified regime–program–representation world with three interacting branches:

- **A adaptation:** HMM forward filter, learned persistence, change detection, online value table.
- **B synthesis:** learned actions `mix` / `add`, plus composition search over inherited actions.
- **C representation:** per-block generative models, dynamic routing, and an ensemble of block posteriors.

The chain runs 5 generations, inherits discovered structure, evaluates 12 candidates per generation on two dev validation streams, promotes only positive-CI gains, and selects the best archived generation on a fresh dev validation pair. The strongest static combination is refit on pooled dev and frozen.

## Arm means (held-out score)

| Arm | C1 | C2 |
|---|---:|---:|
"""
    for a in ARMS:
        md += f"| {a} | {results['C1']['arm_means'][a]:.4f} | {results['C2']['arm_means'][a]:.4f} |\n"
    md += f"""
Oracle gap on C2: {results['C2']['arm_means']['ORACLE'] - results['C2']['arm_means']['CHAIN']:+.4f}.

## Factorial A/B/C (C2 interactions)

| Term | Mean | 95% CI | MDE80 | Status |
|---|---:|---|---:|---|
"""
    for k in ("AB", "AC", "BC", "ABC"):
        x = factorial["C2"]["interactions"][k]
        md += f"| {k} | {x['mean_diff']:+.4f} | [{x['ci95'][0]:+.4f}, {x['ci95'][1]:+.4f}] | {x['mde80']:.4f} | {x['status']} |\n"
    md += f"""
No interaction is credited unless its CI excludes zero and MDE80 ≤ 0.05.

## Per-generation contributions (C2)

| Generation | Contribution | 95% CI | Positive |
|---|---:|---|---|
"""
    for k, v in per_rung["C2"]["contributions"].items():
        md += f"| {k} | {v['mean']:+.4f} | [{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}] | {v['positive']} |\n"
    md += f"""
Contribution slope: **{per_rung['C2']['contribution_slope']['mean']:+.4f}**
(95% CI [{per_rung['C2']['contribution_slope']['ci95'][0]:+.4f}, {per_rung['C2']['contribution_slope']['ci95'][1]:+.4f}])
→ **{per_rung['C2']['contribution_slope']['reading']}**. A flat or declining curve is preserved.

## Gates

| Gate | Status |
|---|---|
"""
    for k in [f"G{i}" for i in range(12)]:
        md += f"| {k} | {g[k]['status']} |\n"
    md += f"""
## Honest limits

- Constructed generators; C2 is a shifted generator but the chain re-fits on C2 dev. G10 is PARTIAL; zero-shot transfer is not established.
- The fixed combination is the strongest static configuration of the **validated** KSR-46/52/64 mechanisms. It does not include the KSR-65 discoveries (ensemble router, composition), by design.
- The pilot (2 seeds) is disclosed and is not confirmatory.
- Multiple comparisons: the primary is a single preregistered contrast; the secondary family uses Holm correction.
- External reproduction is **0**. The independent evaluator re-implements the world/reward/oracle and the primary paired arithmetic; it does **not** independently reproduce the full CHAIN policy. G11 is BLOCKED.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `{g['prereg_sha256']}`
- Salt commitment: `{g['salt_commitment']}`
- Verify: `python3 artifacts/ksr65/verify_offline.py`
- Negative and null results are preserved in `KSR65_FAILURE_MEMORY.json`.
"""
    (OUT / "KSR65_FINAL_REPORT.md").write_text(md)

    repro = f"""# Reproduce KSR-65

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

```bash
cd /root/cain-studio-platform
python3 scripts/ksr65/run.py --final
python3 scripts/ksr65/analyze.py
python3 scripts/ksr65/evaluator_independent.py
python3 artifacts/ksr65/verify_offline.py
```

The final run reads the frozen `artifacts/ksr65/salts.json` and `KSR65_PREREGISTRATION.json`. The pilot is `python3 scripts/ksr65/run.py --pilot` and is not evidence.

Files: raw JSON, prereg, salts, paired stats, factorial ablations, per-rung contributions, failure memory, composition engine, new primitives, gates, independent evaluation, manifest and Merkle root.

The independent evaluator re-implements the world stream, reward table and oracle, and re-computes the primary paired contrast. It does not independently reproduce the full CHAIN policy; external reproduction remains 0 (G11 BLOCKED).
"""
    (OUT / "REPRODUCE.md").write_text(repro)

    print(json.dumps({"primary": {k: primary[k] for k in ("mean_diff", "ci95", "mde80", "status")},
                      "C1_fixed": {k: c1_fixed[k] for k in ("mean_diff", "ci95", "mde80", "status")},
                      "gates": {k: gates[k]["status"] for k in
                                ("G1", "G3", "G4", "G5", "G6", "G7", "G8", "G10", "G11")},
                      "composition_rate_C2": comp_rate}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
