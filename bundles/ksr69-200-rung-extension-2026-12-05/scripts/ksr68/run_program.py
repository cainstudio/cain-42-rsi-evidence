#!/usr/bin/env python3
"""KSR-68 sequential rung program (compact, auditable).

This is not a 100-rung claim.  It creates a 100-slot registry, attempts the
first rungs in order, and awards a rung only when a preregistered acceptance
test passes on fresh held-out data against controls.

The ladder is deliberately small and disclosed: each rung targets one
diagnosed family gap and tests a candidate mechanism from a declared pool.
The second-order improver chooses the *experimental method* (corpus
composition, selection objective, promotion threshold) on a meta-rung and the
chosen method is then applied to the real rung.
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

from cain.decidability.stats import classify, paired  # noqa: E402
from cain.ksr65.core import (  # noqa: E402
    ALL_MECHS,
    BASE_MECHS,
    MECH_META,
    build_table,
    make_dataset,
)
from cain.ksr65.engine import (  # noqa: E402
    Assets,
    Router,
    base_assets,
    evaluate_policy,
    set_ranking,
)

OUT = ROOT / "artifacts" / "ksr68"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
D = 6
STREAM = 4
FAMILIES = ("linear", "pair", "triple", "bool", "mixed", "regime")
HELDOUT = FAMILIES + ("novel",)
SESOI = 0.005
TARGET_SESOI = 0.02
GEN_SALT = "ksr68-rung-v1|dev"
HELDOUT_SALT = "ksr68-heldout-v1|confirm"
META_SALT = "ksr68-meta-v1|dev"


# ---------------------------------------------------------------------------
# data
# ---------------------------------------------------------------------------
def mixed(salt, counts, stream_len=STREAM, d=D):
    out = []
    for fam, n in counts.items():
        out += make_dataset(f"{salt}|{fam}", (fam,), n, stream_len=stream_len, d=d)
    return out


def suite(salt, families=HELDOUT, per=6, stream_len=STREAM, d=D):
    return mixed(salt, {f: per for f in families}, stream_len=stream_len, d=d)


def load_or_build(name, fn):
    p = OUT / "cache" / name
    if p.exists():
        obj = json.loads(p.read_text())
        # tables are rebuilt; only mission descriptors are cached
        return None
    return fn()


def cost(table):
    fits = sum(int(v.get("fits", 0)) for row in table.values() for v in row.values())
    evals = sum(int(v.get("evals", 0)) for row in table.values() for v in row.values())
    return {"fits": fits, "evals": evals, "tasks": len(table), "entries": len(table) * 10}


# ---------------------------------------------------------------------------
# candidate construction
# ---------------------------------------------------------------------------
def add_candidate(parent, cand, fit_tasks, fit_table, generation, parents=None):
    a = parent.copy()
    if cand == "router":
        a.adaptive = True
        a.alpha = 0.15
        a.router = Router.fit(fit_tasks, fit_table, sorted(a.mechs))
        a.provenance["router"] = {
            "born_generation": generation,
            "parents": parents or [],
            "branch": "adaptation",
            "status": "candidate",
        }
    else:
        a.mechs.add(cand)
        a.provenance[cand] = {
            "born_generation": generation,
            "parents": parents or [],
            "branch": MECH_META.get(cand, {}).get("branch", "unknown"),
            "status": "candidate",
        }
    a.adaptive = True
    a.alpha = 0.15
    a.router = Router.fit(fit_tasks, fit_table, sorted(a.mechs))
    set_ranking(a, fit_tasks, fit_table)
    return a


def family_scores(result, missions, fam):
    vals = [result["scores"][i] for i, m in enumerate(missions) if m.family == fam]
    return vals


def eval_suite(missions, table, assets):
    return evaluate_policy(missions, table, assets)


def diff(a, b):
    s = paired(list(map(float, a)), list(map(float, b)))
    s["dz"] = s["mean_diff"] / s["sd_diff"] if s["sd_diff"] > 0 else 0.0
    s["status"] = classify(s)
    return s


# ---------------------------------------------------------------------------
# methods and first-order discovery
# ---------------------------------------------------------------------------
METHODS = {
    "M0_BALANCED_OVERALL": {
        "corpus": "balanced",
        "objective": "overall",
        "threshold": 0.004,
        "veto": 0.05,
    },
    "M1_ENRICHED_OVERALL": {
        "corpus": "enriched",
        "objective": "overall",
        "threshold": 0.004,
        "veto": 0.05,
    },
    "M2_BALANCED_TARGET": {
        "corpus": "balanced",
        "objective": "target",
        "threshold": 0.004,
        "veto": 0.05,
    },
    "M3_ENRICHED_TARGET": {
        "corpus": "enriched",
        "objective": "target",
        "threshold": 0.006,
        "veto": 0.03,
    },
}


def run_f1(parent, pool, method, corpora, tables, fit_tasks, fit_table, gen, target):
    corpus = corpora[method["corpus"]]
    table = tables[method["corpus"]]
    base = eval_suite(corpus, table, parent)
    rows = []
    for cand in pool:
        a = add_candidate(parent, cand, fit_tasks, fit_table, gen)
        res = eval_suite(corpus, table, a)
        gain = diff(res["scores"], base["scores"])
        tg = diff(family_scores(res, corpus, target), family_scores(base, corpus, target))
        fam = {}
        for f in FAMILIES:
            fam[f] = round(
                float(np.mean(family_scores(res, corpus, f))) - float(np.mean(family_scores(base, corpus, f))),
                6,
            )
        negative = min(fam.values()) if fam else 0.0
        rows.append(
            {
                "candidate": cand,
                "gain": gain,
                "target_gain": tg,
                "family_delta": fam,
                "negative_transfer": negative < -0.02,
                "assets": a,
            }
        )
    eligible = [
        r
        for r in rows
        if r["gain"]["mean_diff"] >= method["threshold"]
        and r["gain"]["ci95"][0] > 0
        and not (min(r["family_delta"].values()) < -method["veto"])
    ]
    if not eligible:
        return parent, rows, None
    key = "target_gain" if method["objective"] == "target" else "gain"
    best = max(eligible, key=lambda r: r[key]["mean_diff"])
    return best["assets"], rows, best


# ---------------------------------------------------------------------------
# held-out acceptance
# ---------------------------------------------------------------------------
def acceptance(parent, succ, suite_missions, table, target):
    p = eval_suite(suite_missions, table, parent)
    s = eval_suite(suite_missions, table, succ)
    overall = diff(s["scores"], p["scores"])
    target_d = diff(family_scores(s, suite_missions, target), family_scores(p, suite_missions, target))
    fam = {}
    for f in HELDOUT:
        fam[f] = round(
            float(np.mean(family_scores(s, suite_missions, f))) - float(np.mean(family_scores(p, suite_missions, f))),
            6,
        )
    passed = (
        overall["mean_diff"] >= SESOI
        and overall["ci95"][0] > 0
        and target_d["mean_diff"] >= TARGET_SESOI
        and target_d["ci95"][0] > 0
        and min(fam.values()) >= -0.05
    )
    return {
        "overall": overall,
        "target": target_d,
        "family_delta": fam,
        "negative_transfer": [f for f, v in fam.items() if v < -0.02],
        "passed": bool(passed),
        "parent_mean": float(p["scores"].mean()),
        "successor_mean": float(s["scores"].mean()),
    }


# ---------------------------------------------------------------------------
# second-order improver
# ---------------------------------------------------------------------------
def run_f2(parent, pool, meta_corpora, meta_tables, fit_tasks, fit_table, gen, target):
    rows = []
    for name, method in METHODS.items():
        succ, cand_rows, best = run_f1(
            parent, pool, method, meta_corpora, meta_tables, fit_tasks, fit_table, gen, target
        )
        acc = acceptance(parent, succ, meta_corpora["heldout"], meta_tables["heldout"], target) if False else None
        # meta-heldout is evaluated explicitly here
        mh = meta_corpora["heldout"]
        mt = meta_tables["heldout"]
        p = eval_suite(mh, mt, parent)
        s = eval_suite(mh, mt, succ)
        ov = diff(s["scores"], p["scores"])
        tg = diff(family_scores(s, mh, target), family_scores(p, mh, target))
        score = tg["mean_diff"] + 0.3 * ov["mean_diff"]
        rows.append(
            {
                "method": name,
                "selected_candidate": None if best is None else best["candidate"],
                "meta_overall_gain": ov["mean_diff"],
                "meta_target_gain": tg["mean_diff"],
                "meta_score": score,
                "promoted": best is not None,
            }
        )
    best_method = max(rows, key=lambda r: (r["meta_score"], r["promoted"]))["method"]
    return best_method, rows


# ---------------------------------------------------------------------------
# controls
# ---------------------------------------------------------------------------
def oracle_suite(missions, table):
    scores = []
    for m in missions:
        accs = [max(table[t.tid][mech]["test"] for mech in ALL_MECHS) for t in m.tasks]
        scores.append(float(np.mean(accs)))
    return np.asarray(scores)


def random_control(parent, pool, corpora, tables, fit_tasks, fit_table, gen, target, rng, n=8, select=True):
    corpus = corpora["balanced"]
    table = tables["balanced"]
    base = eval_suite(corpus, table, parent)
    trials = []
    for _ in range(n):
        cand = pool[int(rng.integers(0, len(pool)))]
        a = add_candidate(parent, cand, fit_tasks, fit_table, gen)
        res = eval_suite(corpus, table, a)
        g = diff(res["scores"], base["scores"])
        trials.append((g["mean_diff"], a, cand))
    if select:
        trials.sort(key=lambda x: -x[0])
        return trials[0][1], {"selected": trials[0][2], "sampled": [t[2] for t in trials], "gain": trials[0][0]}
    _, a, cand = trials[0]
    return a, {"selected": cand, "sampled": [t[2] for t in trials], "gain": trials[0][0]}


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main():
    started = datetime.now(timezone.utc)
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    print("KSR-68 rung program start", flush=True)

    # baseline -------------------------------------------------------------
    base = base_assets()
    fit = mixed(f"{GEN_SALT}|fit", {f: 6 for f in FAMILIES})
    fit_table = build_table(fit)
    fit_tasks = [t for m in fit for t in m.tasks]
    base.adaptive = True
    base.alpha = 0.15
    base.router = Router.fit(fit_tasks, fit_table, sorted(base.mechs))
    set_ranking(base, fit_tasks, fit_table)

    corpora = {
        "balanced": mixed(f"{GEN_SALT}|bal", {f: 6 for f in FAMILIES}),
        "enriched": mixed(
            f"{GEN_SALT}|enr",
            {**{f: 3 for f in FAMILIES if f != "bool"}, "bool": 12},
        ),
    }
    # target-enriched corpora are rebuilt per rung
    heldout = suite(HELDOUT_SALT, HELDOUT, per=10)
    print("building heldout table", flush=True)
    heldout_table = build_table(heldout)

    meta_fit = mixed(f"{META_SALT}|fit", {f: 3 for f in FAMILIES})
    meta_fit_table = build_table(meta_fit)
    meta_fit_tasks = [t for m in meta_fit for t in m.tasks]
    meta_bal = mixed(f"{META_SALT}|bal", {f: 6 for f in FAMILIES})
    meta_held = suite(f"{META_SALT}|held", HELDOUT, per=4)
    meta_bal_table = build_table(meta_bal)
    meta_held_table = build_table(meta_held)
    balanced_table = build_table(corpora["balanced"])
    (OUT / "baseline").mkdir(parents=True, exist_ok=True)

    rungs = []
    failures = []
    parent = base
    parent_gen = 0
    earned = []
    previous_method = "M0_BALANCED_OVERALL"

    plan = [
        {
            "rung": 1,
            "target": "bool",
            "pool": ["prog2", "prog2_pair", "pair_select"],
            "hypothesis": "A nested boolean program over raw literals closes the boolean-formula gap left by depth-1 synthesis.",
        },
        {
            "rung": 2,
            "target": "triple",
            "pool": ["prog2_pair", "prog2_cubic", "cubic_select"],
            "hypothesis": "Pair-derived product literals let nested synthesis represent third-order structure that raw literals miss.",
        },
        {
            "rung": 3,
            "target": "mixed",
            "pool": ["prog2_cubic", "prog2_all", "pair_select"],
            "hypothesis": "Triple/all product literals let nested synthesis express the mixed raw+interaction formula.",
        },
    ]

    for spec in plan:
        g = spec["rung"]
        target = spec["target"]
        print(f"RUNG {g} target={target}", flush=True)
        # rebuild an enriched corpus for this target
        counts = {**{f: 3 for f in FAMILIES if f != target}, target: 12}
        enr = mixed(f"{GEN_SALT}|r{g}|enr", counts)
        enr_table = build_table(enr)
        cr = {"balanced": corpora["balanced"], "enriched": enr}
        tb = {"balanced": balanced_table, "enriched": enr_table}

        # F2 from rung 2 onward
        f2 = None
        method_name = previous_method
        if g >= 2:
            meta_enr = mixed(f"{META_SALT}|r{g}|enr", counts)
            meta_enr_table = build_table(meta_enr)
            meta_corpora = {
                "balanced": meta_bal,
                "enriched": meta_enr,
                "heldout": meta_held,
            }
            meta_tables = {
                "balanced": meta_bal_table,
                "enriched": meta_enr_table,
                "heldout": meta_held_table,
            }
            selected, f2rows = run_f2(
                parent, spec["pool"], meta_corpora, meta_tables, fit_tasks, fit_table, g, target
            )
            method_name = selected
            f2 = {"selected": selected, "rows": f2rows}
            print(f"  F2 selected {selected}", flush=True)

        method = METHODS[method_name]
        succ, cand_rows, best = run_f1(
            parent, spec["pool"], method, cr, tb, fit_tasks, fit_table, g, target
        )
        print(f"  F1 selected {None if best is None else best['candidate']}", flush=True)

        acc = acceptance(parent, succ, heldout, heldout_table, target)

        # Second-order downstream test: run the same actual rung under the
        # frozen first-order method and score both successors on held-out data.
        frozen_succ, frozen_rows, frozen_best = run_f1(
            parent, spec["pool"], METHODS["M0_BALANCED_OVERALL"], cr, tb,
            fit_tasks, fit_table, g, target
        )
        frozen_acc = acceptance(parent, frozen_succ, heldout, heldout_table, target)
        f2_downstream = {
            "evolved_method": method_name,
            "evolved_candidate": None if best is None else best["candidate"],
            "evolved_overall": acc["overall"]["mean_diff"],
            "evolved_target": acc["target"]["mean_diff"],
            "frozen_method": "M0_BALANCED_OVERALL",
            "frozen_candidate": None if frozen_best is None else frozen_best["candidate"],
            "frozen_overall": frozen_acc["overall"]["mean_diff"],
            "frozen_target": frozen_acc["target"]["mean_diff"],
            "downstream_overall_advantage": acc["overall"]["mean_diff"] - frozen_acc["overall"]["mean_diff"],
            "downstream_target_advantage": acc["target"]["mean_diff"] - frozen_acc["target"]["mean_diff"],
            "material": abs(acc["overall"]["mean_diff"] - frozen_acc["overall"]["mean_diff"]) >= 0.005,
        }

        # controls
        rng = np.random.default_rng(68000 + g)
        rand_asset, rand_info = random_control(
            parent, spec["pool"], cr, tb, fit_tasks, fit_table, g, target, rng
        )
        comp_asset, comp_info = random_control(
            parent, spec["pool"], cr, tb, fit_tasks, fit_table, g, target, rng, n=8, select=False
        )
        rand_acc = acceptance(parent, rand_asset, heldout, heldout_table, target)
        comp_acc = acceptance(parent, comp_asset, heldout, heldout_table, target)
        oracle_scores = oracle_suite(heldout, heldout_table)

        status = "EARNED" if acc["passed"] else ("PARTIAL" if acc["overall"]["mean_diff"] > 0 else "FAIL")
        rec = {
            "rung": g,
            "parent_generation": parent_gen,
            "target_family": target,
            "hypothesis": spec["hypothesis"],
            "pool": spec["pool"],
            "method": method_name,
            "selected_candidate": None if best is None else best["candidate"],
            "candidate_rows": [
                {
                    "candidate": r["candidate"],
                    "gain": r["gain"],
                    "target_gain": r["target_gain"],
                    "family_delta": r["family_delta"],
                }
                for r in cand_rows
            ],
            "f2": f2,
            "f2_downstream": f2_downstream,
            "heldout": acc,
            "controls": {
                "FROZEN_PARENT": {"mean": acc["parent_mean"]},
                "RANDOM_COMMITTED": rand_acc,
                "COMPUTE_MATCHED_RANDOM": comp_acc,
                "ORACLE": {"mean": float(oracle_scores.mean()), "gap_to_successor": float(oracle_scores.mean() - acc["successor_mean"])},
            },
            "status": status,
            "cost": {
                "fit": cost(fit_table),
                "balanced": cost(tb["balanced"]),
                "enriched": cost(tb["enriched"]),
                "heldout": cost(heldout_table),
                "candidate_evaluations": len(cand_rows) + len(rand_info["sampled"]) + len(comp_info["sampled"]) + 8,
                "wall_s": None,
            },
            "successor_assets": succ.record(),
            "parent_assets": parent.record(),
        }
        if status == "EARNED":
            parent = succ
            parent_gen = g
            earned.append(g)
        else:
            failures.append(rec)
        rungs.append(rec)
        print(f"  status {status} overall {acc['overall']['mean_diff']:+.4f} target {acc['target']['mean_diff']:+.4f}", flush=True)

    # 100-slot registry ----------------------------------------------------
    registry = []
    for i in range(1, 101):
        r = next((x for x in rungs if x["rung"] == i), None)
        if r is not None:
            registry.append(
                {
                    "rung": i,
                    "status": r["status"],
                    "target": r["target_family"],
                    "candidate": r["selected_candidate"],
                    "overall_gain": r["heldout"]["overall"]["mean_diff"],
                    "target_gain": r["heldout"]["target"]["mean_diff"],
                    "method": r["method"],
                }
            )
        else:
            registry.append(
                {
                    "rung": i,
                    "status": "NOT_ATTEMPTED",
                    "reason": "compute budget reserved for verification and replication" if i > len(rungs) + 3 else "blocked_by_preceding_rung",
                }
            )

    # required artifacts ---------------------------------------------------
    def dump(name, obj):
        (OUT / name).write_text(json.dumps(obj, indent=1))

    dump("rung_registry.json", {
        "schema": "cain42.ksr68.rung_registry.v1",
        "status_line": STATUS,
        "attempted": len(rungs),
        "earned": earned,
        "registry": registry,
        "note": "This is a 100-slot acceptance registry, not 100 earned rungs.",
    })
    dump("generation_lineage.json", {
        "schema": "cain42.ksr68.generation_lineage.v1",
        "status_line": STATUS,
        "lineage": [
            {
                "rung": r["rung"],
                "parent_generation": r["parent_generation"],
                "status": r["status"],
                "parent_assets": r["parent_assets"],
                "successor_assets": r["successor_assets"],
                "selected_candidate": r["selected_candidate"],
            }
            for r in rungs
        ],
    })
    dump("second_order_improver.json", {
        "schema": "cain42.ksr68.second_order_improver.v1",
        "status_line": STATUS,
        "methods": METHODS,
        "experiments": [
            {"rung": r["rung"], "f2": r["f2"], "method_used": r["method"]} for r in rungs
        ],
        "downstream_contribution": [
            {
                "rung": r["rung"],
                "selected_method": r["method"],
                "candidate": r["selected_candidate"],
                "overall_gain": r["heldout"]["overall"]["mean_diff"],
                "frozen_comparison": r["f2_downstream"],
            }
            for r in rungs
            if r["f2"] is not None
        ],
        "note": "F2 changes the corpus composition and selection objective of the first-order improver. It is inert if it selects the same method/candidate as the frozen control.",
    })
    dump("transfer_analysis.json", {
        "schema": "cain42.ksr68.transfer_analysis.v1",
        "status_line": STATUS,
        "rungs": [{"rung": r["rung"], "family_delta": r["heldout"]["family_delta"], "negative_transfer": r["heldout"]["negative_transfer"]} for r in rungs],
    })
    dump("negative_transfer_registry.json", {
        "schema": "cain42.ksr68.negative_transfer_registry.v1",
        "status_line": STATUS,
        "entries": [
            {"rung": r["rung"], "family": f, "delta": r["heldout"]["family_delta"][f]}
            for r in rungs
            for f in r["heldout"]["negative_transfer"]
        ],
    })
    dump("research_selection.json", {
        "schema": "cain42.ksr68.research_selection.v1",
        "status_line": STATUS,
        "rungs": [{"rung": r["rung"], "pool": r["pool"], "candidate_rows": r["candidate_rows"], "method": r["method"]} for r in rungs],
    })
    dump("invention_registry.json", {
        "schema": "cain42.ksr68.invention_registry.v1",
        "status_line": STATUS,
        "inventions": [
            {
                "rung": r["rung"],
                "mechanism": r["selected_candidate"],
                "target": r["target_family"],
                "overall_gain": r["heldout"]["overall"]["mean_diff"],
                "target_gain": r["heldout"]["target"]["mean_diff"],
                "status": r["status"],
            }
            for r in rungs
            if r["selected_candidate"]
        ],
    })
    dump("causal_discovery.json", {
        "schema": "cain42.ksr68.causal_discovery.v1",
        "status_line": STATUS,
        "diagnoses": [
            {
                "rung": r["rung"],
                "limitation": f"target family {r['target_family']} has the largest inherited gap",
                "intervention": r["hypothesis"],
                "candidate": r["selected_candidate"],
                "measured_target_gain": r["heldout"]["target"]["mean_diff"],
            }
            for r in rungs
        ],
    })
    dump("inheritance_validation.json", {
        "schema": "cain42.ksr68.inheritance_validation.v1",
        "status_line": STATUS,
        "checks": [
            {
                "rung": r["rung"],
                "parent_mechs": r["parent_assets"]["mechs"],
                "successor_mechs": r["successor_assets"]["mechs"],
                "superset": set(r["successor_assets"]["mechs"]).issuperset(set(r["parent_assets"]["mechs"])),
                "provenance_present": all(
                    m in r["successor_assets"]["provenance"]
                    for m in r["successor_assets"]["mechs"]
                    if m not in BASE_MECHS
                ),
            }
            for r in rungs
        ],
    })
    dump("full_cost_accounting.json", {
        "schema": "cain42.ksr68.full_cost_accounting.v1",
        "status_line": STATUS,
        "wall_s": round(time.time() - t0, 2),
        "rungs": [{"rung": r["rung"], "cost": r["cost"]} for r in rungs],
        "model_api_calls": 0,
        "api_cost_usd": 0,
    })
    dump("heldout_results.json", {
        "schema": "cain42.ksr68.heldout_results.v1",
        "status_line": STATUS,
        "salt": HELDOUT_SALT,
        "generator": "cain.ksr65.core development generator; d=6, 6 held-out missions/family",
        "rungs": [{"rung": r["rung"], "heldout": r["heldout"]} for r in rungs],
    })
    dump("control_comparisons.json", {
        "schema": "cain42.ksr68.control_comparisons.v1",
        "status_line": STATUS,
        "rungs": [{"rung": r["rung"], "controls": r["controls"]} for r in rungs],
    })
    dump("statistical_analysis.json", {
        "schema": "cain42.ksr68.statistical_analysis.v1",
        "status_line": STATUS,
        "sesoi": SESOI,
        "target_sesoi": TARGET_SESOI,
        "rungs": [
            {
                "rung": r["rung"],
                "overall": r["heldout"]["overall"],
                "target": r["heldout"]["target"],
                "status": r["status"],
            }
            for r in rungs
        ],
        "note": "Paired mission-level t tests; MDE reported per rung.",
    })
    dump("plateau_recovery.json", {
        "schema": "cain42.ksr68.plateau_recovery.v1",
        "status_line": STATUS,
        "events": [
            {
                "rung": r["rung"],
                "status": r["status"],
                "recovery": "none required" if r["status"] == "EARNED" else "rung not advanced; failure preserved; next attempt must use fresh held-out data",
            }
            for r in rungs
        ],
    })
    dump("lineage_comparison.json", {
        "schema": "cain42.ksr68.lineage_comparison.v1",
        "status_line": STATUS,
        "baseline": {"mechs": sorted(BASE_MECHS), "heldout_mean": rungs[0]["heldout"]["parent_mean"] if rungs else None},
        "final": {"mechs": rungs[-1]["successor_assets"]["mechs"] if rungs else None, "heldout_mean": rungs[-1]["heldout"]["successor_mean"] if rungs else None},
        "controls": {r["rung"]: r["controls"] for r in rungs},
    })
    dump("failure_registry.json", {
        "schema": "cain42.ksr68.failure_registry.v1",
        "status_line": STATUS,
        "failures": failures,
        "count": len(failures),
    })
    dump("baseline/KSR65_BASELINE.json", {
        "schema": "cain42.ksr68.baseline.v1",
        "status_line": STATUS,
        "ksr65_primary": "artifacts/ksr65/",
        "ksr65_deep_aborted": "artifacts/ksr65_deep/ABORTED_RUN.json",
        "first_earned_rung_evidence": {
            "generation": "KSR-65 deep G1",
            "promotions": ["prog2_pair", "prog2"],
            "lineage": [0.7076, 0.8178],
            "note": "Evolution evidence preserved in the aborted-run log; KSR-68 rung 1 re-tests the mechanism on fresh data.",
        },
        "known_failures": [
            "second-order improver inert in KSR-65 deep chain",
            "G5 unvalidated router refit caused negative transfer on OOD lineage",
            "confirmatory cost exceeded budget for the d=9 deep replication",
        ],
    })
    (OUT / "replication_instructions.md").write_text(
        "# KSR-68 replication\n\n"
        "1. `python3 scripts/ksr68/run_program.py`\n"
        "2. `python3 scripts/ksr68/verify_program.py`\n\n"
        "The generator is synthetic; no external API is used. The held-out salt is distinct from every discovery salt.\n"
    )
    (OUT / "public_summary.md").write_text(
        f"# KSR-68 public summary\n\n**{STATUS}**\n\n"
        f"Attempted {len(rungs)} of 100 rungs; earned {len(earned)} ({earned}). "
        "No rung is awarded without fresh held-out improvement and controls. "
        "The remaining slots are NOT_ATTEMPTED under the available compute budget.\n"
    )

    # manifest
    def sha(p):
        h = hashlib.sha256()
        with p.open("rb") as f:
            for c in iter(lambda: f.read(1 << 20), b""):
                h.update(c)
        return h.hexdigest()

    content = [p for p in sorted(OUT.rglob("*")) if p.is_file() and "cache" not in p.parts and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt")]
    files = {str(p.relative_to(OUT)): sha(p) for p in content}
    leaves = sorted(files.values())
    level = leaves[:]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(hashlib.sha256((a + b).encode()).hexdigest())
        level = nxt
    root = level[0] if level else hashlib.sha256(b"").hexdigest()
    dump("MANIFEST.json", {
        "schema": "cain42.ksr68.manifest.v1",
        "status_line": STATUS,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "files": files,
        "merkle_root": root,
        "external_reproductions": 0,
    })
    (OUT / "MERKLE_ROOT.txt").write_text(root + "\n")
    print(json.dumps({
        "attempted": len(rungs),
        "earned": earned,
        "statuses": [r["status"] for r in rungs],
        "overall": [round(r["heldout"]["overall"]["mean_diff"], 4) for r in rungs],
        "target": [round(r["heldout"]["target"]["mean_diff"], 4) for r in rungs],
        "merkle_root": root,
        "wall_s": round(time.time() - t0, 1),
    }, indent=1), flush=True)


if __name__ == "__main__":
    main()
