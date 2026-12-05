#!/usr/bin/env python3
"""Finalize the preregistered 24-seed KSR-65 campaign into the Phase-12 package.

This script does NOT modify the frozen preregistration, salts, raw run files or
historical artifacts.  It reads KSR65_RAW.json, builds the evidence artifacts,
runs the missing 2x2x2 component ablation on the *same* confirmatory streams
(clearly labelled post-hoc, because the frozen runner did not emit it), and
writes a manifest/Merkle root.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "ksr65"))

import core  # noqa: E402
import run as runner  # noqa: E402
from cain.decidability.stats import classify, paired  # noqa: E402

OUT = ROOT / "artifacts" / "ksr65"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
SESOI = 0.05
SUITES = {"C1": 1, "C2": 2}
N_REG = {"C1": 4, "C2": 5}


def dump(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1))
    return OUT / name


def sha(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def merkle(hashes):
    if not hashes:
        return hashlib.sha256(b"").hexdigest()
    level = sorted(hashes)
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(hashlib.sha256((a + b).encode()).hexdigest())
        level = nxt
    return level[0]


def contrast(a, b):
    s = paired(list(map(float, a)), list(map(float, b)))
    s["dz"] = s["mean_diff"] / s["sd_diff"] if s["sd_diff"] > 0 else 0.0
    s["direction"] = "positive" if s["mean_diff"] > 0 else ("negative" if s["mean_diff"] < 0 else "zero")
    s["status"] = classify(s)
    return s


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [1.0] * m
    prev = 0.0
    for rank, i in enumerate(order):
        v = min(1.0, (m - rank) * pvals[i])
        v = max(v, prev)
        adj[i] = v
        prev = v
    return adj


def ols_trend(xs, ys):
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    n = len(xs)
    mx, my = xs.mean(), ys.mean()
    sxx = float(((xs - mx) ** 2).sum())
    slope = float(((xs - mx) * (ys - my)).sum() / sxx) if sxx else 0.0
    resid = ys - (my + slope * (xs - mx))
    s2 = float((resid**2).sum() / max(1, n - 2))
    se = math.sqrt(s2 / sxx) if sxx else float("inf")
    ci = [slope - 1.645 * se, slope + 1.645 * se]
    return {"slope": slope, "se": se, "ci90": ci, "n": n}


def per_seed_arm(rows, arm):
    return [float(r["arms"][arm]["score"]) for r in rows]


def reconstruct_policy(row):
    idx = int(row["selection"]["chosen_generation"]) - 1
    rec = row["chain_hist"][idx]["policy"]
    return core.Policy(
        actions=tuple(rec["actions"]),
        blocks=tuple(rec["blocks"]),
        router=rec["router"],
        fixed_block=rec["fixed_block"],
        transition_p=float(rec["transition_p"]),
        use_change=bool(rec["use_change"]),
        change_threshold=float(rec["change_threshold"]),
        online_table=bool(rec["online_table"]),
        discovered=tuple(row["chain_final"].get("discovered", [])),
    )


def cell_policy(p, A, B, C, n_reg):
    q = p.clone()
    if not A:
        q = q.clone(transition_p=0.0, use_change=False, online_table=False)
    if not B:
        q = q.clone(actions=tuple(core.OPS))
    if not C:
        q = q.clone(blocks=("linear",), router="fixed", fixed_block="linear")
    return q


def eval_cell(seed, variant, n_reg, suite_salt, policy, ts):
    cfit = core.make_stream(
        f"ksr65-{seed}-{variant}-conf-fit", runner.FIT_MISSIONS, variant, n_reg=n_reg, salt=f"{suite_salt}|conf"
    )
    ctest = core.make_stream(
        f"ksr65-{seed}-{variant}-conf-test", runner.TEST_MISSIONS, variant, n_reg=n_reg, salt=f"{suite_salt}|conf"
    )
    return runner.eval_on(policy, cfit, ctest, n_reg, ts)


def main():
    started = datetime.now(timezone.utc)
    t0 = time.time()
    raw_path = OUT / "KSR65_RAW.json"
    if not raw_path.exists():
        raise SystemExit("KSR65_RAW.json not found; wait for the preregistered run")
    raw = json.loads(raw_path.read_text())
    prereg = json.loads((OUT / "KSR65_PREREGISTRATION.json").read_text())
    salts = json.loads((OUT / "salts.json").read_text())
    commitment = json.loads((OUT / "SALTS_COMMITMENT.json").read_text())
    suite_salts = {"C1": salts["c1_salt"], "C2": salts["c2_salt"]}
    rows_by_suite = raw["rows"]

    # prereg integrity + defect record
    prereg_hash = sha(OUT / "KSR65_PREREGISTRATION.json")
    prereg_ok = prereg_hash == commitment["prereg_sha256"]
    frozen = prereg.get("frozen_at_utc")
    timestamp_defect = frozen is not None and frozen > "2026-12-05T12:06:00Z"

    # ------------------------------------------------------------------
    # arm means and contrasts
    # ------------------------------------------------------------------
    arm_means = {}
    arm_scores = {}
    for suite, rows in rows_by_suite.items():
        arm_scores[suite] = {}
        for arm in rows[0]["arms"]:
            arm_scores[suite][arm] = per_seed_arm(rows, arm)
            arm_means[f"{suite}:{arm}"] = float(np.mean(arm_scores[suite][arm]))

    primary_suite = "C2"
    primary = contrast(
        arm_scores[primary_suite]["CHAIN"], arm_scores[primary_suite]["FIXED_COMBINATION"]
    )
    primary["suite"] = primary_suite
    primary["decision"] = (
        "PASS" if primary["mean_diff"] >= SESOI and primary["ci95"][0] > 0 and primary["mde80"] <= SESOI
        else "NEGATIVE" if primary["mean_diff"] <= -SESOI and primary["ci95"][1] < 0 and primary["mde80"] <= SESOI
        else "NULL_UNDERPOWERED" if primary["mde80"] > SESOI
        else "NULL"
    )

    contrasts = {}
    for suite, rows in rows_by_suite.items():
        contrasts[suite] = {}
        names = [a for a in rows[0]["arms"] if a not in ("CHAIN", "ORACLE")]
        pvals = []
        for arm in names:
            c = contrast(arm_scores[suite]["CHAIN"], arm_scores[suite][arm])
            contrasts[suite][arm] = c
            pvals.append(c["p"])
        adj = holm(pvals)
        for arm, a in zip(names, adj):
            contrasts[suite][arm]["p_holm"] = a
        contrasts[suite]["ORACLE_minus_CHAIN"] = contrast(
            arm_scores[suite]["ORACLE"], arm_scores[suite]["CHAIN"]
        )

    # ------------------------------------------------------------------
    # per-generation contributions
    # ------------------------------------------------------------------
    per_rung = {}
    for suite, rows in rows_by_suite.items():
        curves = [r["per_gen_scores"] for r in rows]
        n_gens = len(curves[0])
        deltas = []
        for g in range(1, n_gens):
            a = [c[g] for c in curves]
            b = [c[g - 1] for c in curves]
            d = contrast(a, b)
            d["generation"] = g + 1
            d["before"] = float(np.mean(b))
            d["after"] = float(np.mean(a))
            d["contribution"] = d["mean_diff"]
            d["cost"] = "one generation, 12 candidate evaluations, 120 fit + 2x120 validation missions"
            deltas.append(d)
        means = [float(np.mean([c[g] for c in curves])) for g in range(n_gens)]
        trend = ols_trend(list(range(1, n_gens + 1)), means)
        ratios = []
        for i in range(1, len(deltas)):
            prev = deltas[i - 1]["mean_diff"]
            cur = deltas[i]["mean_diff"]
            ratios.append(cur / prev if prev > 0 else None)
        flags = {
            "regression": any(d["ci95"][1] < 0 for d in deltas),
            "accelerating": trend["ci90"][0] > 0,
            "saturating": len(deltas) >= 2 and abs(deltas[-1]["mean_diff"]) <= 0.01 and abs(deltas[-2]["mean_diff"]) <= 0.01,
            "constant": (max(d["mean_diff"] for d in deltas) - min(d["mean_diff"] for d in deltas)) <= 0.02,
            "multiplicative": bool(ratios) and all(r is not None and r > 1.05 for r in ratios),
        }
        if flags["regression"]:
            classification = "REGRESSION"
        elif flags["accelerating"]:
            classification = "ACCELERATING"
        elif flags["saturating"]:
            classification = "SATURATION"
        elif flags["constant"]:
            classification = "CONSTANT"
        elif flags["multiplicative"]:
            classification = "MULTIPLICATIVE"
        else:
            classification = "DIMINISHING_OR_MIXED"
        per_rung[suite] = {
            "generation_scores": curves,
            "means": means,
            "deltas": deltas,
            "trend": trend,
            "flags": flags,
            "classification": classification,
        }

    # ------------------------------------------------------------------
    # discovered primitives / failure memory
    # ------------------------------------------------------------------
    promoted_all = []
    failures = []
    composition_seeds = {"C1": 0, "C2": 0}
    for suite, rows in rows_by_suite.items():
        for r in rows:
            for g, h in enumerate(r["chain_hist"], 1):
                for p in h["promoted"]:
                    rec = {
                        "suite": suite,
                        "seed": r["seed"],
                        "generation": g,
                        "branch": p["branch"],
                        "name": p["name"],
                        "gain": p["gain"],
                        "ci": p["ci"],
                    }
                    promoted_all.append(rec)
                    if p["name"].startswith("compose:"):
                        composition_seeds[suite] += 1
                promoted_names = {p["name"] for p in h["promoted"]}
                for p in h["top"]:
                    if p["name"] not in promoted_names:
                        failures.append(
                            {
                                "suite": suite,
                                "seed": r["seed"],
                                "generation": g,
                                "branch": p["branch"],
                                "name": p["name"],
                                "gain": p["gain"],
                                "ci": p["ci"],
                                "reason": "below_promotion_threshold_or_no_positive_ci",
                            }
                        )
    composition_rate = {
        k: composition_seeds[k] / len(rows_by_suite[k]) for k in rows_by_suite
    }

    # ------------------------------------------------------------------
    # post-hoc 2x2x2 component ablation on the same confirmatory streams
    # ------------------------------------------------------------------
    factorial_rows = {}
    factorial_effects = {}
    factorial_additive = {}
    for suite, rows in rows_by_suite.items():
        variant = SUITES[suite]
        n_reg = N_REG[suite]
        salt = suite_salts[suite]
        cells = {}
        for r in rows:
            p = reconstruct_policy(r)
            seed = r["seed"]
            ts = 12000 + seed
            vals = {}
            for A in (0, 1):
                for B in (0, 1):
                    for C in (0, 1):
                        q = cell_policy(p, A, B, C, n_reg)
                        vals[f"A{A}B{B}C{C}"] = eval_cell(seed, variant, n_reg, salt, q, ts)["score"]
            cells[seed] = vals
            print(f"factorial {suite} seed {seed} done", flush=True)
        factorial_rows[suite] = cells
        keys = sorted(cells)

        def vec(key):
            return np.asarray([cells[s][key] for s in keys], float)

        def effect(terms):
            out = np.zeros(len(keys))
            for coef, key in terms:
                out += coef * vec(key)
            return out

        eff = {}
        for name, idx in (("A", 0), ("B", 1), ("C", 2)):
            terms = []
            for key in cells[keys[0]]:
                bits = [int(key[1]), int(key[3]), int(key[5])]
                sign = 1 if bits[idx] else -1
                terms.append((sign / 4.0, key))
            s = contrast(effect(terms), [0.0] * len(keys))
            s["mde80"] = 2.8 * s["se"] if s["se"] else 0.0
            eff[f"main_{name}"] = s
        for name, i, j in (("AB", 0, 1), ("AC", 0, 2), ("BC", 1, 2)):
            terms = []
            for key in cells[keys[0]]:
                bits = [int(key[1]), int(key[3]), int(key[5])]
                sign = (1 if bits[i] else -1) * (1 if bits[j] else -1)
                terms.append((sign / 4.0, key))
            s = contrast(effect(terms), [0.0] * len(keys))
            s["mde80"] = 2.8 * s["se"] if s["se"] else 0.0
            eff[f"interaction_{name}"] = s
        terms = []
        for key in cells[keys[0]]:
            bits = [int(key[1]), int(key[3]), int(key[5])]
            sign = (1 if bits[0] else -1) * (1 if bits[1] else -1) * (1 if bits[2] else -1)
            terms.append((sign / 4.0, key))
        s = contrast(effect(terms), [0.0] * len(keys))
        s["mde80"] = 2.8 * s["se"] if s["se"] else 0.0
        eff["interaction_ABC"] = s
        factorial_effects[suite] = eff
        base = float(vec("A0B0C0").mean())
        full = float(vec("A1B1C1").mean())
        sum_main = sum(eff[f"main_{n}"]["mean"] for n in ("A", "B", "C"))
        factorial_additive[suite] = {
            "base": base,
            "full": full,
            "sum_main": sum_main,
            "additive_prediction": base + sum_main,
            "observed_minus_additive": full - (base + sum_main),
        }

    # ------------------------------------------------------------------
    # gates
    # ------------------------------------------------------------------
    audit = json.loads((OUT / "KSR65_FORENSIC_AUDIT.json").read_text())
    matrix = json.loads((OUT / "KSR65_CAPABILITY_MATRIX.json").read_text())
    gates = {}
    gates["G0"] = {
        "status": "PASS" if audit.get("studies_scanned", 0) >= 20 and len(matrix.get("mechanisms", [])) >= 20 else "FAIL",
        "reading": f"{audit.get('studies_scanned')} historical studies scanned; {len(matrix.get('mechanisms', []))} capabilities classified; historical evidence untouched",
    }
    comp = {}
    for arm, label in (
        ("FIXED_ADAPTATION", "adaptation"),
        ("FIXED_SYNTHESIS", "synthesis"),
        ("FIXED_REPRESENTATION", "representation"),
    ):
        comp[label] = contrast(arm_scores["C2"][arm], arm_scores["C2"]["INHERIT_ONLY"])
    n_ok = sum(1 for v in comp.values() if v["ci95"][0] > 0)
    gates["G1"] = {
        "status": "PASS" if n_ok == 3 else ("PARTIAL" if n_ok >= 1 else "FAIL"),
        "reading": "; ".join(f"{k} {v['mean_diff']:+.3f} (CI {v['ci95'][0]:+.3f}..{v['ci95'][1]:+.3f})" for k, v in comp.items()),
        "branch_contrasts": comp,
    }
    any_comp = any(p["name"].startswith("compose:") for p in promoted_all) or any(
        any(a.startswith("compose(") for a in r["chain_final"]["actions"]) for r in rows_by_suite["C2"]
    )
    gates["G2"] = {
        "status": "PASS" if any_comp else "FAIL",
        "reading": "composition candidate discovered/stored" if any_comp else "no composition discovered",
    }
    gates["G3"] = {
        "status": "PASS" if composition_rate.get("C2", 0) >= 0.5 else ("PARTIAL" if composition_rate.get("C2", 0) > 0 else "FAIL"),
        "reading": f"C2 composition-discovery seed rate {composition_rate.get('C2', 0):.3f}; C1 {composition_rate.get('C1', 0):.3f}",
        "composition_rate": composition_rate,
    }
    components = ["FIXED_ADAPTATION", "FIXED_SYNTHESIS", "FIXED_REPRESENTATION", "FIXED_COMBINATION"]
    best_comp = max(components, key=lambda a: float(np.mean(arm_scores["C2"][a])))
    g4 = contrast(arm_scores["C2"]["CHAIN"], arm_scores["C2"][best_comp])
    gates["G4"] = {
        "status": "PASS" if g4["mean_diff"] >= SESOI and g4["ci95"][0] > 0 and g4["mde80"] <= SESOI else ("PARTIAL" if g4["mean_diff"] > 0 and g4["p"] < 0.05 else "FAIL"),
        "reading": f"CHAIN - {best_comp} = {g4['mean_diff']:+.4f} (CI {g4['ci95'][0]:+.4f}..{g4['ci95'][1]:+.4f}, MDE {g4['mde80']:.4f})",
        "contrast": g4,
        "best_component": best_comp,
    }
    inter_names = ("interaction_AB", "interaction_AC", "interaction_BC", "interaction_ABC")
    pos_inter = [
        k for k in inter_names
        if factorial_effects["C2"][k]["mean"] > 0
        and factorial_effects["C2"][k]["ci95"][0] > 0
        and factorial_effects["C2"][k]["mde80"] <= SESOI
    ]
    gates["G5"] = {
        "status": "PASS" if pos_inter else "FAIL",
        "reading": "positive interactions with CI>0 and MDE<=SESOI: " + (", ".join(pos_inter) if pos_inter else "none"),
        "effects_C2": factorial_effects["C2"],
        "effects_C1": factorial_effects["C1"],
        "additive": factorial_additive,
        "note": "post-hoc component ablation on the frozen confirmatory streams; the frozen runner did not emit it",
    }
    g6a = contrast(arm_scores["C2"]["CHAIN"], arm_scores["C2"]["RESET"])
    g6b = contrast(arm_scores["C2"]["CHAIN"], arm_scores["C2"]["INHERIT_ONLY"])
    g6_ok = (
        g6a["mean_diff"] >= SESOI and g6a["ci95"][0] > 0 and g6a["mde80"] <= SESOI
        and g6b["mean_diff"] >= SESOI and g6b["ci95"][0] > 0 and g6b["mde80"] <= SESOI
    )
    gates["G6"] = {
        "status": "PASS" if g6_ok else ("PARTIAL" if (g6a["mean_diff"] > 0 or g6b["mean_diff"] > 0) else "FAIL"),
        "reading": f"CHAIN-RESET {g6a['mean_diff']:+.4f} (MDE {g6a['mde80']:.4f}); CHAIN-INHERIT_ONLY {g6b['mean_diff']:+.4f} (MDE {g6b['mde80']:.4f})",
        "contrasts": {"vs_RESET": g6a, "vs_INHERIT_ONLY": g6b},
    }
    pos_gens = sum(1 for d in per_rung["C2"]["deltas"] if d["mean_diff"] > 0 and d["ci95"][0] > 0)
    gates["G7"] = {
        "status": "PASS" if pos_gens >= 2 else ("PARTIAL" if pos_gens == 1 else "FAIL"),
        "reading": f"{pos_gens} generations have positive contributions with CI>0 on C2; classification {per_rung['C2']['classification']}",
        "deltas": per_rung["C2"]["deltas"],
    }
    c1 = contrast(arm_scores["C1"]["CHAIN"], arm_scores["C1"]["FIXED_COMBINATION"])
    g8_ok = primary["decision"] == "PASS" and c1["mean_diff"] >= -0.01
    gates["G8"] = {
        "status": "PASS" if g8_ok else ("PARTIAL" if primary["decision"] == "PASS" else "FAIL"),
        "reading": f"primary C2 {primary['mean_diff']:+.4f} ({primary['decision']}); C1 {c1['mean_diff']:+.4f}",
        "primary": primary,
        "C1": c1,
    }
    gates["G9"] = {
        "status": "PASS" if all(len(per_rung[s]["deltas"]) >= 4 for s in per_rung) else "FAIL",
        "reading": f"per-rung deltas measured for {list(per_rung)}; C2 classification {per_rung['C2']['classification']}",
        "per_rung": per_rung,
    }
    gates["G10"] = {
        "status": "PARTIAL",
        "reading": "C2 is a shifted generator; the chain re-fits on C2 dev. Zero-shot transfer is a secondary analysis only.",
        "note": "preregistered PARTIAL by construction",
    }
    gates["G11"] = {
        "status": "BLOCKED",
        "reading": "external independent reproduction requires an external researcher; the internal verifier is not external reproduction",
    }
    critical = ["G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8", "G9"]
    if all(gates[k]["status"] == "PASS" for k in critical):
        overall = "PASS_INTERNAL"
    elif sum(gates[k]["status"] == "PASS" for k in critical) >= len(critical) - 2:
        overall = "PARTIAL"
    else:
        overall = "FAIL"

    # ------------------------------------------------------------------
    # write artifacts
    # ------------------------------------------------------------------
    dump("KSR65_STATISTICAL_VALIDATION.json", {
        "schema": "cain42.ksr65.statistical_validation.v1",
        "status_line": STATUS,
        "primary": primary,
        "primary_decision_rule": prereg["analysis"]["primary_decision"],
        "secondary": contrasts,
        "holm_family_size": len(contrasts["C2"]) - 1,
        "sesoi": SESOI,
        "alpha": 0.05,
        "power": 0.80,
        "note": "paired by seed; MDE80 gate is applied before any positive claim",
    })
    dump("KSR65_CROSS_MECHANISM_RESULTS.json", {
        "schema": "cain42.ksr65.cross_mechanism_results.v1",
        "status_line": STATUS,
        "arm_means": arm_means,
        "arm_scores": {s: {a: [float(x) for x in v] for a, v in d.items()} for s, d in arm_scores.items()},
        "contrasts": contrasts,
        "branch_reproduction": comp,
        "primary": primary,
        "matched_budget": "identical seeds, streams and candidate budgets; see KSR65_RESOURCE_AUDIT.json",
    })
    dump("KSR65_FACTORIAL_ABLATIONS.json", {
        "schema": "cain42.ksr65.factorial_ablations.v1",
        "status_line": STATUS,
        "design": "2x2x2 post-hoc component ablation of the final CHAIN policy on the frozen confirmatory streams",
        "provenance": "post-hoc supplement; not emitted by the frozen runner",
        "cells": factorial_rows,
        "effects": factorial_effects,
        "additive": factorial_additive,
    })
    dump("KSR65_PER_RUNG_CONTRIBUTIONS.json", {
        "schema": "cain42.ksr65.per_rung_contributions.v1",
        "status_line": STATUS,
        "fixed_evaluation_scale": "same confirmatory stream per suite; per-generation policy scored on it",
        "suites": per_rung,
        "note": "No increasing score is forced. A flat, saturating or negative curve is preserved.",
    })
    dump("KSR65_GENERATIONAL_LINEAGE.json", {
        "schema": "cain42.ksr65.generational_lineage.v1",
        "status_line": STATUS,
        "lineage": {
            suite: [
                {
                    "seed": r["seed"],
                    "generations": r["chain_hist"],
                    "chosen_generation": r["selection"]["chosen_generation"],
                    "per_gen_scores": r["per_gen_scores"],
                    "final_policy": r["chain_final"],
                }
                for r in rows
            ]
            for suite, rows in rows_by_suite.items()
        },
    })
    dump("KSR65_NEW_PRIMITIVES.json", {
        "schema": "cain42.ksr65.new_primitives.v1",
        "status_line": STATUS,
        "promotions": promoted_all,
        "composition_seed_rate": composition_rate,
        "canonical_target": "compose(add,mix)",
        "note": "Compositions are validated only where the world's structural synergy exists; elsewhere they are the mean of their parents.",
    })
    dump("KSR65_FAILURE_MEMORY.json", {
        "schema": "cain42.ksr65.failure_memory.v1",
        "status_line": STATUS,
        "failures": failures,
        "counts_by_branch": {
            b: sum(1 for f in failures if f["branch"] == b)
            for b in sorted({f["branch"] for f in failures})
        },
        "retry_rule": "A failed candidate may become useful after the inherited action/block set changes; exact repeats are suppressed unless the dependency closure changed.",
    })
    dump("KSR65_COMPOSITION_ENGINE.json", {
        "schema": "cain42.ksr65.composition_engine.v1",
        "status_line": STATUS,
        "architecture": {
            "A_adaptation": "HMM forward filter, transition persistence grid, change detection, optional online reward table",
            "B_synthesis": "base actions + learned mix/add + composition search over available actions",
            "C_representation": "per-block Gaussian generative models, fixed/dynamic/ensemble routing, composite block",
            "composition": "compose(a,b) over inherited actions; synergy credited only where the world has a structural bonus",
            "meta": "branch hit-rate weighting of the 12-candidate budget",
            "inheritance": "actions, blocks, router, thresholds and provenance across 5 generations",
        },
        "canonical_world": {
            "C1": "4 regimes; in-distribution confirmatory",
            "C2": "5 regimes; shifted generator with a synergy composition target",
        },
        "final_policies": {
            suite: [r["chain_final"] for r in rows] for suite, rows in rows_by_suite.items()
        },
    })
    dump("KSR65_RESOURCE_AUDIT.json", {
        "schema": "cain42.ksr65.resource_audit.v1",
        "status_line": STATUS,
        "raw_wall_s": raw.get("wall_s"),
        "per_seed_wall_s": {suite: [r.get("wall_s") for r in rows] for suite, rows in rows_by_suite.items()},
        "seeds": {suite: len(rows) for suite, rows in rows_by_suite.items()},
        "candidate_evaluations_per_generation": 12,
        "generations": 5,
        "matched_arms": "all arms scored on the same per-seed confirmatory streams",
        "factorial_evals": {suite: 8 * len(rows) for suite, rows in rows_by_suite.items()},
        "model_api_calls": 0,
        "api_cost_usd": 0,
        "note": "Pure local Python; no external API calls or spending.",
    })
    dump("KSR65_HELDOUT_RESULTS.json", {
        "schema": "cain42.ksr65.heldout_results.v1",
        "status_line": STATUS,
        "suites": {
            "C1": {"role": "in-distribution confirmatory", "variant": 1, "regimes": 4, "seeds": len(rows_by_suite["C1"])},
            "C2": {"role": "shifted-generator confirmatory", "variant": 2, "regimes": 5, "seeds": len(rows_by_suite["C2"])},
        },
        "primary": primary,
        "C1_contrast": c1,
        "arm_means": arm_means,
        "note": "C2 is an independently generated shifted suite, not a new seed of C1.",
    })
    dump("KSR65_BREAKTHROUGH_GATES.json", {
        "schema": "cain42.ksr65.breakthrough_gates.v1",
        "status_line": STATUS,
        "overall": overall,
        "critical_gates": critical,
        "gates": gates,
        "rule": "A positive score cannot compensate for a failed critical gate. External reproduction is BLOCKED, so no final PASS is claimed.",
    })
    dump("KSR65_DEVIATIONS.json", {
        "schema": "cain42.ksr65.deviations.v1",
        "status_line": STATUS,
        "deviations": [
            "The frozen runner did not emit the preregistered 2x2x2 factorial; it was computed post-hoc on the frozen confirmatory streams and is labelled as such.",
            "ADAPTIVE_ONLY, SYNTHESIS_ONLY and REPRESENTATION_ONLY are aliases of the fixed component arms in the frozen runner; the preregistration discloses this.",
            "The preregistration's frozen_at_utc (2026-12-05T12:35:00Z) is later than the salt commitment (12:05:35Z) and the run start (12:05); this timestamp defect is preserved rather than corrected.",
            "External publication/reproduction is blocked by default-deny authorization.",
        ],
        "preregistration_hash": prereg_hash,
        "preregistration_hash_matches_commitment": prereg_ok,
        "frozen_at_utc": frozen,
        "timestamp_defect": timestamp_defect,
        "historical_evidence_modified": False,
    })

    # report
    lines = []
    lines.append("# KSR-65 — Cross-Mechanism Recursive Intelligence Compounding\n\n")
    lines.append(f"**Status: {STATUS}**\n\n")
    lines.append("## Primary result\n\n")
    lines.append(
        f"CHAIN − FIXED_COMBINATION on the shifted confirmatory suite C2: **{primary['mean_diff']:+.4f}** "
        f"(95% CI {primary['ci95'][0]:+.4f} .. {primary['ci95'][1]:+.4f}, MDE80 {primary['mde80']:.4f}) → "
        f"**{primary['decision']}**.\n\n"
    )
    lines.append(
        f"C1 (in-distribution): CHAIN − FIXED_COMBINATION = {c1['mean_diff']:+.4f} "
        f"(CI {c1['ci95'][0]:+.4f}..{c1['ci95'][1]:+.4f}).\n\n"
    )
    lines.append("## Per-rung contributions (C2)\n\n")
    lines.append("| Generation | Before | After | Contribution | 95% CI |\n|---:|---:|---:|---:|---|\n")
    for d in per_rung["C2"]["deltas"]:
        lines.append(
            f"| {d['generation']} | {d['before']:.4f} | {d['after']:.4f} | {d['contribution']:+.4f} | "
            f"{d['ci95'][0]:+.4f}..{d['ci95'][1]:+.4f} |\n"
        )
    lines.append(
        f"\nClassification: **{per_rung['C2']['classification']}**; trend slope "
        f"{per_rung['C2']['trend']['slope']:+.4f} (90% CI {per_rung['C2']['trend']['ci90'][0]:+.4f}.."
        f"{per_rung['C2']['trend']['ci90'][1]:+.4f}).\n\n"
    )
    lines.append("## Component interaction (post-hoc 2×2×2, C2)\n\n")
    lines.append("| Term | Mean | 95% CI | MDE80 |\n|---|---:|---|---:|\n")
    for k, v in factorial_effects["C2"].items():
        lines.append(f"| {k} | {v['mean']:+.4f} | {v['ci95'][0]:+.4f}..{v['ci95'][1]:+.4f} | {v['mde80']:.4f} |\n")
    lines.append(
        f"\nObserved minus additive prediction: {factorial_additive['C2']['observed_minus_additive']:+.4f}.\n\n"
    )
    lines.append("## Gates\n\n| Gate | Status | Reading |\n|---|---:|---|\n")
    for k, v in gates.items():
        lines.append(f"| {k} | **{v['status']}** | {v['reading']} |\n")
    lines.append("\n## Discovered primitives\n\n")
    if promoted_all:
        for p in promoted_all[:40]:
            lines.append(f"- {p['suite']} seed {p['seed']} G{p['generation']} {p['branch']} `{p['name']}` gain {p['gain']:+.4f} CI {p['ci']}\n")
    else:
        lines.append("- No candidate passed the promotion threshold.\n")
    lines.append("\n## What failed\n\n")
    lines.append(f"{len(failures)} candidate promotions were rejected. Counts by branch: {json.dumps({b: sum(1 for f in failures if f['branch']==b) for b in sorted({f['branch'] for f in failures})})}.\n\n")
    lines.append("## Governance / limits\n\n")
    lines.append(
        "- No external independent reproduction exists; G11 is BLOCKED. The internal verifier is not an external lab.\n"
    )
    lines.append(
        "- The factorial is post-hoc. The timestamp defect in the preregistration is preserved in KSR65_DEVIATIONS.json.\n"
    )
    lines.append(
        "- A positive final score cannot compensate for a failed critical gate. The overall status is "
        f"**{overall}**.\n\n"
    )
    lines.append("**AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. LEVEL E: NOT ESTABLISHED.**\n")
    (OUT / "KSR65_FINAL_REPORT.md").write_text("".join(lines))

    # manifest
    content = [
        p for p in sorted(OUT.iterdir())
        if p.is_file() and p.name not in (
            "KSR65_MANIFEST.json",
            "KSR65_MERKLE_ROOT.txt",
            "KSR65_SIGNED_SEAL_RECORD.json",
            "KSR65_REPRODUCTION_PACKAGE.json",
        )
    ]
    files = {p.name: sha(p) for p in content}
    root = merkle(list(files.values()))
    dump("KSR65_MANIFEST.json", {
        "schema": "cain42.ksr65.manifest.v1",
        "status_line": STATUS,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "study": "KSR-65",
        "files": files,
        "merkle_root": root,
        "raw": "KSR65_RAW.json",
        "preregistration": "KSR65_PREREGISTRATION.json",
        "preregistration_hash": prereg_hash,
        "external_reproductions": 0,
    })
    (OUT / "KSR65_MERKLE_ROOT.txt").write_text(root + "\n")
    dump("KSR65_SIGNED_SEAL_RECORD.json", {
        "schema": "cain42.ksr65.signed_seal.v1",
        "status_line": STATUS,
        "merkle_root": root,
        "signature_status": "UNSIGNED_LOCAL_NO_AUTHORIZATION_KEY",
        "note": "Local integrity seal only; not an external cryptographic signature.",
    })
    dump("KSR65_REPRODUCTION_PACKAGE.json", {
        "schema": "cain42.ksr65.reproduction_package.v1",
        "status_line": STATUS,
        "merkle_root": root,
        "run_command": "python3 scripts/ksr65/run.py --final",
        "finalize_command": "python3 scripts/ksr65/finalize_evidence.py",
        "verify_command": "python3 scripts/ksr65/verify_final.py",
        "dependencies": ["python3", "numpy", "scipy"],
        "seeds": {"C1": len(rows_by_suite["C1"]), "C2": len(rows_by_suite["C2"]), "generations": 5},
        "external_publication": "BLOCKED_PENDING_AUTHORIZATION",
    })

    print(json.dumps({
        "primary": primary,
        "C1": c1,
        "classification_C2": per_rung["C2"]["classification"],
        "gates": {k: v["status"] for k, v in gates.items()},
        "overall": overall,
        "merkle_root": root,
        "wall_s": round(time.time() - t0, 1),
    }, indent=1))


if __name__ == "__main__":
    main()
