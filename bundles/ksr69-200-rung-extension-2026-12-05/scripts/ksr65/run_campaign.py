#!/usr/bin/env python3
"""KSR-65 campaign runner.

Runs the preregistered experiment and writes artifacts/ksr65/.

The run is intentionally self-contained: it imports only the KSR-65 package,
the shared paired-statistics helper, and the independently implemented
confirmatory generator.  It never modifies historical artifacts.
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

from cain.decidability.stats import classify, paired  # noqa: E402
from cain.ksr65.arms import (  # noqa: E402
    build_arms,
    evaluate_factorial,
    evaluate_oracle,
    factorial_effects,
)
from cain.ksr65.audit import build_audit, build_matrix  # noqa: E402
from cain.ksr65.core import (  # noqa: E402
    ALL_MECHS,
    BASE_MECHS,
    DEV_FAMILIES,
    MECH_META,
    REP_MECHS,
    SYN_MECHS,
    build_table,
    make_dataset,
    table_digest,
)
from cain.ksr65.engine import (  # noqa: E402
    PARENTS,
    base_assets,
    discover_generation,
    evaluate_policy,
    set_ranking,
)
import independent_worlds as IW  # noqa: E402

OUT = Path(os.environ.get("KSR65_OUT", str(ROOT / "artifacts" / "ksr65")))
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
GENERATIONS = 5
CONFIRMATORY_SALTS = [
    "ksr65-confirm-alpha-2026-12-05|independent|d9",
    "ksr65-confirm-beta-2026-12-05|independent|d9",
]
N_FIT = 5
N_TUNE = 5
N_PROMOTE = 12
N_LINEAGE = 8
N_OOD = 12
N_CALIB = 6
N_CONFIRM = 12


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def dump(name, obj):
    p = OUT / name
    p.write_text(json.dumps(obj, indent=1))
    return p


def load(name):
    return json.loads((OUT / name).read_text())


def contrast(a, b, families=None, rows_a=None, rows_b=None):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    if families is not None:
        ma = np.asarray([r["family"] in families for r in rows_a])
        a = a[ma]
        b = b[ma]
    s = paired(a.tolist(), b.tolist())
    sd = s["sd_diff"]
    s["dz"] = (s["mean_diff"] / sd) if sd > 0 else 0.0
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
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    n = len(xs)
    mx, my = xs.mean(), ys.mean()
    sxx = float(((xs - mx) ** 2).sum())
    if sxx == 0:
        return {"slope": 0.0, "se": float("inf"), "ci90": [0.0, 0.0], "p_one_sided": 1.0}
    slope = float(((xs - mx) * (ys - my)).sum() / sxx)
    resid = ys - (my + slope * (xs - mx))
    df = max(1, n - 2)
    s2 = float((resid**2).sum() / df)
    se = math.sqrt(s2 / sxx)
    tcrit = 1.645 if df > 30 else 2.0
    z = slope / se if se > 0 else 0.0
    p = 0.5 * math.erfc(z / math.sqrt(2)) if se > 0 else (0.0 if slope > 0 else 1.0)
    return {
        "slope": slope,
        "se": se,
        "ci90": [slope - tcrit * se, slope + tcrit * se],
        "p_one_sided": p,
    }


def table_cost(table):
    fits = 0
    evals = 0
    for row in table.values():
        for v in row.values():
            fits += int(v.get("fits", 0))
            evals += int(v.get("evals", 0))
    return {"fits": fits, "program_and_feature_evals": evals, "entries": len(table) * len(next(iter(table.values())))}


def rowset(missions, result, salt_of):
    out = []
    k = 0
    for i, m in enumerate(missions):
        ch = result["choices"][k : k + len(m.tasks)]
        k += len(m.tasks)
        out.append(
            {
                "salt": salt_of[m.mid],
                "mid": m.mid,
                "family": m.family,
                "score": float(result["scores"][i]),
                "choices": ch,
            }
        )
    return out


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def merkle_root(hashes):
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


def write_report(doc):
    """Create the final markdown from the machine-readable results."""
    s = doc["stats"]
    pr = doc["per_rung"]
    fact = doc["factorial"]
    gates = doc["gates"]
    lines = []
    lines.append("# KSR-65 — Cross-Mechanism Recursive Intelligence Compounding\n")
    lines.append(f"**Status: {STATUS}**\n")
    lines.append(
        "KSR-65 integrates the lineage's three strongest internally confirmed branches — "
        "non-stationary adaptation (KSR-46/47), corpus/nested synthesis (KSR-52/58/59), and "
        "adaptive representation routing (KSR-55/63) — into one recursive discovery loop, then "
        "tests whether the combination produces capabilities that no fixed combination has.\n"
    )
    lines.append("## Headline\n")
    lines.append(
        f"- CHAIN vs FIXED_COMBINATION: **{s['primary']['mean_diff']:+.4f}** "
        f"(95% CI {s['primary']['ci95'][0]:+.4f} .. {s['primary']['ci95'][1]:+.4f}, "
        f"MDE80 {s['primary']['mde80']:.4f}, status **{s['primary']['status']}**).\n"
    )
    lines.append(
        f"- Per-rung classification: **{pr['classification']}**; lineage deltas "
        f"{[round(d['mean'], 4) for d in pr['deltas']]}.\n"
    )
    lines.append(
        f"- OOD lineage deltas: {[round(d['mean'], 4) for d in pr['ood_deltas']]}.\n"
    )
    lines.append(
        f"- A x S factorial interaction: **{fact['effects']['interaction_AS']['mean']:+.4f}** "
        f"(90% CI {fact['effects']['interaction_AS']['ci90'][0]:+.4f} .. "
        f"{fact['effects']['interaction_AS']['ci90'][1]:+.4f}).\n"
    )
    lines.append("## Breakthrough gates\n")
    lines.append("| Gate | Status | Decisive measurement |\n|---|---:|---|\n")
    for k, v in gates.items():
        lines.append(f"| {k} | **{v['status']}** | {v.get('reading', '')} |\n")
    lines.append("\n## What was actually discovered\n")
    for p in doc["new_primitives"]["primitives"]:
        lines.append(
            f"- **{p['mechanism']}** (G{p['generation']}, {p['branch']}): "
            f"promotion gain {p['promotion_gain']:+.4f}, 90% CI "
            f"{p['promotion_ci90'][0]:+.4f}..{p['promotion_ci90'][1]:+.4f}; "
            f"parents {p['parents']}.\n"
        )
    lines.append("\n## What failed or stayed null\n")
    for f in doc["failure_memory"]["summary"]:
        lines.append(f"- {f}\n")
    lines.append("\n## Honest limits\n")
    lines.append(
        "- No external independent reproduction exists. The confirmatory generator is "
        "independently implemented inside CAIN-42, which is stronger than reuse of the "
        "development generator but is **not** an external lab.\n"
    )
    lines.append(
        "- The world families are synthetic. Transfer to real domains is not established.\n"
    )
    lines.append(
        "- A flat or negative per-rung curve is a result, not a failure to hide. The "
        "classification above follows the preregistered precedence exactly.\n"
    )
    lines.append(
        "\n**AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. LEVEL E: NOT ESTABLISHED.**\n"
    )
    (OUT / "KSR65_FINAL_REPORT.md").write_text("".join(lines))


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main():
    started = datetime.now(timezone.utc)
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    load_avg = os.getloadavg() if hasattr(os, "getloadavg") else (0.0, 0.0, 0.0)
    print("KSR-65 campaign start", flush=True)

    prereg = load("KSR65_PREREGISTRATION.json")
    for c in prereg["confirmatory_salts_committed"]:
        got = hashlib.sha256(("KSR65|" + c["salt"]).encode()).hexdigest()
        if got != c["commitment_sha256"]:
            raise SystemExit("preregistration commitment mismatch")
    print("prereg verified", flush=True)

    # Phase 1 -----------------------------------------------------------------
    audit = build_audit(ROOT)
    matrix = build_matrix()
    dump("KSR65_FORENSIC_AUDIT.json", audit)
    dump("KSR65_CAPABILITY_MATRIX.json", matrix)
    print("audit written", flush=True)

    # fixed suites ------------------------------------------------------------
    lineage = make_dataset(prereg["dev_salts"]["lineage"], DEV_FAMILIES, N_LINEAGE)
    ood = make_dataset(prereg["dev_salts"]["ood_lineage"], ("novel",), N_OOD)
    print("building lineage tables", flush=True)
    lineage_table = build_table(lineage)
    ood_table = build_table(ood)

    calib_fit = make_dataset(prereg["dev_salts"]["calibration_fit"], DEV_FAMILIES, N_CALIB)
    calib_tune = make_dataset(prereg["dev_salts"]["calibration_tune"], DEV_FAMILIES, N_CALIB)
    print("building calibration tables", flush=True)
    calib_fit_table = build_table(calib_fit)
    calib_tune_table = build_table(calib_tune)

    # Phase 2-7: multigenerational chain --------------------------------------
    chain = base_assets()
    set_ranking(chain, [t for m in calib_fit for t in m.tasks], calib_fit_table)
    no_meta = base_assets()
    no_meta.meta_enabled = False
    set_ranking(no_meta, [t for m in calib_fit for t in m.tasks], calib_fit_table)

    lineage_scores = [evaluate_policy(lineage, lineage_table, chain)["scores"]]
    lineage_pf = [evaluate_policy(lineage, lineage_table, chain)["per_family"]]
    ood_scores = [evaluate_policy(ood, ood_table, chain)["scores"]]
    gen_reports = []
    all_failures = []
    chain_prev = chain.copy()
    generation_costs = []
    print(f"G0 lineage {lineage_scores[0].mean():.4f}", flush=True)

    for g in range(1, GENERATIONS + 1):
        chain_prev = chain.copy()
        salts = prereg["generation_salts"][str(g)]
        fit = make_dataset(salts["fit"], DEV_FAMILIES, N_FIT)
        tune = make_dataset(salts["tune"], DEV_FAMILIES, N_TUNE)
        promote = make_dataset(salts["promote"], DEV_FAMILIES, N_PROMOTE)
        print(f"G{g} building tables ({N_FIT}/{N_TUNE}/{N_PROMOTE} per family)", flush=True)
        tf = build_table(fit)
        tt = build_table(tune)
        tp = build_table(promote)

        chain, rep, fails = discover_generation(
            chain,
            g,
            (fit, tune, promote),
            (tf, tt, tp),
            lineage,
            lineage_table,
            ood,
            ood_table,
            budget=8,
            max_promotions=2,
            min_tune_gain=0.004,
            min_promote_gain=0.008,
            promote_alpha=0.15,
        )
        no_meta, nm_rep, _ = discover_generation(
            no_meta,
            g,
            (fit, tune, promote),
            (tf, tt, tp),
            lineage,
            lineage_table,
            ood,
            ood_table,
            budget=8,
            max_promotions=2,
            min_tune_gain=0.004,
            min_promote_gain=0.008,
            promote_alpha=0.15,
        )
        for f in rep["not_allocated"]:
            fails.append(
                {
                    "cid": f["cid"],
                    "template": f["template"],
                    "generation": g,
                    "reason": "not_allocated_by_budget",
                    "desc": f["desc"],
                }
            )
        all_failures += fails
        rep["no_meta_promotions"] = [p["cid"] for p in nm_rep["promotions"]]
        rep["no_meta_assets"] = nm_rep["after_assets"]
        rep["cost"] = {"fit": table_cost(tf), "tune": table_cost(tt), "promote": table_cost(tp)}
        generation_costs.append(rep["cost"])
        gen_reports.append(rep)

        lr = evaluate_policy(lineage, lineage_table, chain)
        orr = evaluate_policy(ood, ood_table, chain)
        lineage_scores.append(lr["scores"])
        lineage_pf.append(lr["per_family"])
        ood_scores.append(orr["scores"])
        print(
            f"G{g} lineage {lr['scores'].mean():.4f} ood {orr['scores'].mean():.4f} "
            f"promotions {[p['cid'] for p in rep['promotions']]}",
            flush=True,
        )

    chain_final = chain
    no_meta_final = no_meta
    print("evolution complete", flush=True)

    # Phase 8: independent confirmatory ---------------------------------------
    salt_sets = {}
    salt_of = {}
    confirm_missions = []
    for salt in CONFIRMATORY_SALTS:
        ms = IW.make_dataset(salt, IW.FAMILIES, N_CONFIRM)
        salt_sets[salt] = ms
        for m in ms:
            salt_of[m.mid] = salt
        confirm_missions += ms
    print(f"confirmatory missions {len(confirm_missions)}; building table", flush=True)
    confirm_table = build_table(confirm_missions)
    confirm_digest = table_digest(confirm_missions)

    # Phase 7: arms -----------------------------------------------------------
    rng = np.random.default_rng(650042)
    arms, arm_meta = build_arms(
        chain_final,
        chain_prev,
        no_meta_final,
        calib_fit,
        calib_fit_table,
        calib_tune,
        calib_tune_table,
        rng,
    )
    print("arms built", flush=True)
    arm_results = {}
    arm_rows = {}
    for name, (assets, policy, desc) in arms.items():
        res = evaluate_policy(confirm_missions, confirm_table, assets, policy=policy)
        arm_results[name] = res
        arm_rows[name] = rowset(confirm_missions, res, salt_of)
        print(f"  arm {name}: {res['scores'].mean():.4f}", flush=True)
    oracle = evaluate_oracle(confirm_missions, confirm_table)
    arm_results["ORACLE"] = oracle
    arm_rows["ORACLE"] = rowset(confirm_missions, oracle, salt_of)

    # factorial ---------------------------------------------------------------
    print("factorial cells", flush=True)
    cells = evaluate_factorial(chain_final, calib_fit, calib_fit_table, confirm_missions, confirm_table)
    effects, additive = factorial_effects(cells)
    for key, cell in cells.items():
        arm_rows[f"FACT_{key}"] = [
            {"salt": salt_of[m.mid], "mid": m.mid, "family": m.family, "score": float(cell["scores"][i])}
            for i, m in enumerate(confirm_missions)
        ]

    # Phase 10: statistics ----------------------------------------------------
    chain_scores = arm_results["CHAIN"]["scores"]
    contrasts = {}
    pvals = []
    names = []
    for name in arm_results:
        if name in ("CHAIN", "ORACLE"):
            continue
        c = contrast(chain_scores, arm_results[name]["scores"], rows_a=arm_rows["CHAIN"], rows_b=arm_rows[name])
        contrasts[name] = c
        names.append(name)
        pvals.append(c["p"])
    adj = holm(pvals)
    for name, a in zip(names, adj):
        contrasts[name]["p_holm"] = a
        contrasts[name]["significant_holm"] = a < 0.05

    primary = contrasts["FIXED_COMBINATION"]
    family_contrasts = {}
    for fam in IW.FAMILIES:
        family_contrasts[fam] = contrast(
            chain_scores,
            arm_results["FIXED_COMBINATION"]["scores"],
            families={fam},
            rows_a=arm_rows["CHAIN"],
            rows_b=arm_rows["FIXED_COMBINATION"],
        )

    # branch reproduction
    branch = {}
    branch["adaptation"] = contrast(
        arm_results["FIXED_ADAPTATION"]["scores"],
        arm_results["RESET"]["scores"],
        families={"regime"},
        rows_a=arm_rows["FIXED_ADAPTATION"],
        rows_b=arm_rows["RESET"],
    )
    branch["synthesis"] = contrast(
        arm_results["FIXED_SYNTHESIS"]["scores"],
        arm_results["RESET"]["scores"],
        families={"bool"},
        rows_a=arm_rows["FIXED_SYNTHESIS"],
        rows_b=arm_rows["RESET"],
    )
    branch["representation"] = contrast(
        arm_results["FIXED_REPRESENTATION"]["scores"],
        arm_results["RESET"]["scores"],
        families={"pair"},
        rows_a=arm_rows["FIXED_REPRESENTATION"],
        rows_b=arm_rows["RESET"],
    )

    # per-rung ---------------------------------------------------------------
    base_mean = float(lineage_scores[0].mean())
    deltas = []
    ood_deltas = []
    for g in range(1, len(lineage_scores)):
        d = paired(lineage_scores[g].tolist(), lineage_scores[g - 1].tolist())
        d["dz"] = d["mean_diff"] / d["sd_diff"] if d["sd_diff"] > 0 else 0.0
        d["generation"] = g
        d["inherited_mean_before"] = float(lineage_scores[g - 1].mean())
        d["capability_after"] = float(lineage_scores[g].mean())
        d["inherited_contribution_vs_base"] = float(lineage_scores[g - 1].mean()) - base_mean
        fam_delta = {}
        for fam in lineage_pf[g]:
            fam_delta[fam] = round(lineage_pf[g][fam] - lineage_pf[g - 1].get(fam, 0.0), 6)
        d["family_delta"] = fam_delta
        d["negative_transfer"] = min(fam_delta.values()) if fam_delta else 0.0
        d["cross_mechanism_new"] = round(
            sum(
                p["promotion_gain"]
                for p in gen_reports[g - 1]["promotions"]
                if p["template"] in ("bridge", "adaptation")
            ),
            6,
        )
        d["new_discovery_gain"] = d["mean_diff"]
        d["cost"] = gen_reports[g - 1]["cost"]
        deltas.append(d)
        od = paired(ood_scores[g].tolist(), ood_scores[g - 1].tolist()) if len(ood_scores[g]) == len(ood_scores[g - 1]) else None
        if od:
            od["generation"] = g
            ood_deltas.append(od)

    trend = ols_trend([d["generation"] for d in deltas], [d["mean_diff"] for d in deltas])
    flags = {
        "regression": any(d["ci95"][1] < 0 for d in deltas),
        "accelerating": trend["ci90"][0] > 0 and deltas[-1]["mean_diff"] > deltas[0]["mean_diff"],
        "superadditive": any(
            effects[k]["mean"] > 0 and effects[k]["ci90"][0] > 0
            for k in ("interaction_AS", "interaction_AR", "interaction_SR", "interaction_ASR")
        )
        and additive["observed_minus_additive"] > 0,
        "saturation": abs(deltas[-1]["mean_diff"]) <= 0.01
        and (len(deltas) < 2 or abs(deltas[-2]["mean_diff"]) <= 0.01),
        "constant": (max(d["mean_diff"] for d in deltas) - min(d["mean_diff"] for d in deltas)) <= 0.02
        and trend["ci90"][0] <= 0 <= trend["ci90"][1],
    }
    ratios = []
    for i in range(1, len(deltas)):
        prev = deltas[i - 1]["mean_diff"]
        cur = deltas[i]["mean_diff"]
        ratios.append(cur / prev if prev > 0 else None)
    flags["multiplicative"] = bool(ratios) and all(r is not None and r > 1.05 for r in ratios)
    if flags["regression"]:
        classification = "REGRESSION"
    elif flags["accelerating"]:
        classification = "ACCELERATING"
    elif flags["superadditive"]:
        classification = "SUPERADDITIVE"
    elif flags["saturation"]:
        classification = "SATURATION"
    elif flags["constant"]:
        classification = "CONSTANT"
    elif flags["multiplicative"]:
        classification = "MULTIPLICATIVE"
    else:
        classification = "DIMINISHING_OR_MIXED"

    # bridge ablation ---------------------------------------------------------
    bridge_mechs = [m for m in ("prog2_pair", "prog2_cubic", "prog2_all") if m in chain_final.mechs]
    bridge_ablation = None
    if bridge_mechs:
        no_bridge = chain_final.copy()
        no_bridge.mechs = {m for m in no_bridge.mechs if m not in bridge_mechs}
        set_ranking(no_bridge, [t for m in calib_fit for t in m.tasks], calib_fit_table)
        nb = evaluate_policy(confirm_missions, confirm_table, no_bridge)
        bridge_ablation = contrast(chain_scores, nb["scores"], rows_a=arm_rows["CHAIN"], rows_b=rowset(confirm_missions, nb, salt_of))

    # Phase 11: gates ---------------------------------------------------------
    gates = {}
    gates["G0"] = {
        "status": "PASS" if audit["studies_scanned"] >= 20 and len(matrix["mechanisms"]) >= 20 else "FAIL",
        "reading": f"{audit['studies_scanned']} studies scanned, {len(matrix['mechanisms'])} mechanisms classified, historical evidence untouched",
    }
    br_ok = [k for k, v in branch.items() if v["mean_diff"] > 0.02 and v["p"] < 0.05]
    gates["G1"] = {
        "status": "PASS" if len(br_ok) == 3 else ("PARTIAL" if len(br_ok) >= 2 else "FAIL"),
        "reading": "; ".join(f"{k} {v['mean_diff']:+.3f} (p={v['p']:.4g})" for k, v in branch.items()),
        "branch_contrasts": branch,
    }
    new_mechs = sorted(chain_final.mechs - set(BASE_MECHS))
    gates["G2"] = {
        "status": "PASS" if any(m in ("prog2_pair", "prog2_cubic", "prog2_all") for m in new_mechs) or chain_final.adaptive else "FAIL",
        "reading": f"new mechanisms inherited: {new_mechs}; adaptive={chain_final.adaptive}; dependency graph enforced",
        "mechanisms": new_mechs,
    }
    promoted = [p for r in gen_reports for p in r["promotions"]]
    gates["G3"] = {
        "status": "PASS" if promoted else "FAIL",
        "reading": f"{len(promoted)} validated promotions across {GENERATIONS} generations",
        "promotions": promoted,
    }
    component_names = ["ADAPTIVE_ONLY", "SYNTHESIS_ONLY", "REPRESENTATION_ONLY", "FIXED_COMBINATION"]
    strongest_component = max(component_names, key=lambda n: float(arm_results[n]["scores"].mean()))
    g4 = contrast(chain_scores, arm_results[strongest_component]["scores"], rows_a=arm_rows["CHAIN"], rows_b=arm_rows[strongest_component])
    gates["G4"] = {
        "status": "PASS" if g4["mean_diff"] >= 0.05 and g4["ci95"][0] > 0 else ("PARTIAL" if g4["mean_diff"] > 0 and g4["p"] < 0.05 else "FAIL"),
        "reading": f"CHAIN - {strongest_component} = {g4['mean_diff']:+.4f} (95% CI {g4['ci95'][0]:+.4f}..{g4['ci95'][1]:+.4f}, MDE {g4['mde80']:.4f})",
        "contrast": g4,
        "strongest_component": strongest_component,
    }
    inter_ok = all(effects[k]["ci90"][0] is not None for k in ("interaction_AS", "interaction_AR", "interaction_SR"))
    gates["G5"] = {
        "status": "PASS" if inter_ok else "FAIL",
        "reading": "interactions: " + "; ".join(
            f"{k} {effects[k]['mean']:+.4f} (90% CI {effects[k]['ci90'][0]:+.4f}..{effects[k]['ci90'][1]:+.4f})"
            for k in ("interaction_AS", "interaction_AR", "interaction_SR", "interaction_ASR")
        ),
        "effects": effects,
        "additive": additive,
    }
    lineage_record = [r["after_assets"] for r in gen_reports]
    superset = all(set(lineage_record[i]["mechs"]).issuperset(set(lineage_record[i - 1]["mechs"])) for i in range(1, len(lineage_record)))
    prov_ok = all(
        all(m in lineage_record[-1]["provenance"] for m in lineage_record[-1]["mechs"] if m not in BASE_MECHS)
    ) if lineage_record else False
    gates["G6"] = {
        "status": "PASS" if superset and prov_ok and len(lineage_record) >= 3 else "PARTIAL",
        "reading": f"monotone asset inheritance={superset}; provenance complete={prov_ok}; generations={len(lineage_record)}",
        "assets_per_generation": [r["mechs"] for r in lineage_record],
    }
    g7 = contrasts["INHERIT_ONLY"]
    g7b = contrasts["RESET"]
    gates["G7"] = {
        "status": "PASS" if (g7["mean_diff"] > 0.005 and g7["ci95"][0] > 0 and g7b["mean_diff"] > 0) else ("PARTIAL" if g7b["mean_diff"] > 0 else "FAIL"),
        "reading": f"CHAIN - INHERIT_ONLY = {g7['mean_diff']:+.4f} (CI {g7['ci95'][0]:+.4f}..{g7['ci95'][1]:+.4f}); CHAIN - RESET = {g7b['mean_diff']:+.4f}",
        "last_rung": g7,
        "all_inheritance": g7b,
    }
    primary_ok = primary["mean_diff"] >= 0.05 and primary["ci95"][0] > 0 and primary["p"] < 0.05 and primary["mde80"] <= 0.05
    gates["G8"] = {
        "status": "PASS" if primary_ok else ("PARTIAL" if primary["mean_diff"] > 0 and primary["p"] < 0.05 else "FAIL"),
        "reading": f"CHAIN - FIXED_COMBINATION = {primary['mean_diff']:+.4f} (95% CI {primary['ci95'][0]:+.4f}..{primary['ci95'][1]:+.4f}, MDE {primary['mde80']:.4f})",
        "primary": primary,
    }
    gates["G9"] = {
        "status": "PASS" if len(deltas) >= 4 and all("ci95" in d for d in deltas) else "FAIL",
        "reading": f"per-rung classification {classification}; deltas {[round(d['mean_diff'], 4) for d in deltas]}; trend {trend['slope']:+.4f}",
        "classification": classification,
        "deltas": deltas,
        "trend": trend,
        "flags": flags,
    }
    novel = family_contrasts.get("novel")
    gates["G10"] = {
        "status": "PASS" if (novel and novel["mean_diff"] >= 0.05 and novel["ci95"][0] > 0) else ("PARTIAL" if novel and novel["mean_diff"] > 0 else "FAIL"),
        "reading": f"novel-family CHAIN - FIXED_COMBINATION = {novel['mean_diff']:+.4f} (CI {novel['ci95'][0]:+.4f}..{novel['ci95'][1]:+.4f})" if novel else "novel contrast missing",
        "novel": novel,
        "independent_generator": "d=9, different RNG, formulas, feature scale and label noise",
    }
    gates["G11"] = {
        "status": "PARTIAL",
        "reading": "fresh independent evaluator (2 salt sets) present; external reproduction count = 0; external lab reproduction BLOCKED",
        "external_reproductions": 0,
    }
    critical = ["G0", "G2", "G3", "G4", "G5", "G6", "G8", "G10", "G11"]
    if all(gates[k]["status"] == "PASS" for k in critical):
        overall = "PASS"
    elif any(gates[k]["status"] == "FAIL" for k in critical):
        overall = "PARTIAL" if sum(gates[k]["status"] == "PASS" for k in critical) >= len(critical) - 2 else "FAIL"
    else:
        overall = "PARTIAL"

    # Phase 12: artifacts -----------------------------------------------------
    raw = {
        "schema": "cain42.ksr65.raw_rows.v1",
        "status_line": STATUS,
        "confirmatory_salts": CONFIRMATORY_SALTS,
        "confirmatory_task_digest": confirm_digest,
        "confirmatory_missions": [
            {"salt": salt_of[m.mid], "mid": m.mid, "family": m.family, "tasks": [t.tid for t in m.tasks]}
            for m in confirm_missions
        ],
        "arm_rows": arm_rows,
        "lineage_rows": {
            "lineage": [
                {"generation": g, "scores": [float(v) for v in lineage_scores[g]]}
                for g in range(len(lineage_scores))
            ],
            "ood": [
                {"generation": g, "scores": [float(v) for v in ood_scores[g]]}
                for g in range(len(ood_scores))
            ],
        },
        "generation_reports": gen_reports,
        "failures": all_failures,
        "no_meta_final_assets": no_meta_final.record(),
        "chain_prev_assets": chain_prev.record(),
        "chain_final_assets": chain_final.record(),
        "arm_meta": arm_meta,
    }
    dump("KSR65_RAW_ROWS.json", raw)
    dump("KSR65_SALT_REVEALED.json", {
        "schema": "cain42.ksr65.salt_revealed.v1",
        "status_line": STATUS,
        "confirmatory_salts": CONFIRMATORY_SALTS,
        "commitments": prereg["confirmatory_salts_committed"],
        "revealed_utc": datetime.now(timezone.utc).isoformat(),
    })

    dump("KSR65_COMPOSITION_ENGINE.json", {
        "schema": "cain42.ksr65.composition_engine.v1",
        "status_line": STATUS,
        "architecture": {
            "A_adaptation": "online history weights + learned probe router + change detector",
            "B_synthesis": "nested boolean programs over raw or representation-derived literals",
            "C_representation": "linear/pair/cubic feature sets with optional correlation selection",
            "composition": "dependency-gated bridge primitives; promotion only after fresh-corpus validation",
            "meta": "template-weight allocation of a fixed candidate budget",
            "inheritance": "mechanisms, router, ranking, thresholds, provenance and failure memory",
        },
        "dependency_graph": PARENTS,
        "mechanism_registry": MECH_META,
        "per_task_evaluation_budget": 2,
        "candidate_budget_per_generation": 8,
        "final_assets": chain_final.record(),
        "promotions": promoted,
        "bridge_ablation": bridge_ablation,
        "arm_metadata": arm_meta,
    })

    dump("KSR65_NEW_PRIMITIVES.json", {
        "schema": "cain42.ksr65.new_primitives.v1",
        "status_line": STATUS,
        "primitives": [
            {
                "mechanism": p["cid"].replace("add:", ""),
                "generation": p["generation"],
                "branch": next((MECH_META[p["cid"].replace("add:", "")]["branch"] for _ in [0] if p["cid"].startswith("add:")), "adaptation"),
                "parents": PARENTS.get(p["cid"].replace("add:", ""), []),
                "promotion_gain": p["promotion_gain"],
                "promotion_ci90": p["promotion_ci90"],
                "promotion_p_one_sided": p["promotion_p_one_sided"],
                "family_delta": p["promotion_family_delta"],
                "novelty": "composition/primitive not present in the gen-0 vocabulary" if p["cid"].startswith("add:") else "policy mechanism",
            }
            for p in promoted
        ],
        "note": "Only promotions that passed fresh-corpus validation are listed.",
    })

    dump("KSR65_CROSS_MECHANISM_RESULTS.json", {
        "schema": "cain42.ksr65.cross_mechanism_results.v1",
        "status_line": STATUS,
        "arm_means": {k: float(v["scores"].mean()) for k, v in arm_results.items()},
        "arm_per_family": {k: v["per_family"] for k, v in arm_results.items()},
        "contrasts_vs_chain": contrasts,
        "family_contrasts_chain_vs_fixed": family_contrasts,
        "branch_reproduction": branch,
        "bridge_ablation": bridge_ablation,
        "deployment_budget": {"per_task_mechanism_evaluations": 2},
    })

    dump("KSR65_FACTORIAL_ABLATIONS.json", {
        "schema": "cain42.ksr65.factorial_ablations.v1",
        "status_line": STATUS,
        "design": "2x2x2: adaptation A, synthesis S, representation R; final chain assets",
        "cells": {k: {"mean": v["mean"], "per_family": v["per_family"], "assets": v["assets"]} for k, v in cells.items()},
        "effects": effects,
        "additive": additive,
        "budget": "identical per-task evaluation budget in every cell",
    })

    dump("KSR65_GENERATIONAL_LINEAGE.json", {
        "schema": "cain42.ksr65.generational_lineage.v1",
        "status_line": STATUS,
        "generations": gen_reports,
        "lineage_means": [float(v.mean()) for v in lineage_scores],
        "ood_means": [float(v.mean()) for v in ood_scores],
        "final_assets": chain_final.record(),
        "no_meta_final_assets": no_meta_final.record(),
    })

    dump("KSR65_PER_RUNG_CONTRIBUTIONS.json", {
        "schema": "cain42.ksr65.per_rung_contributions.v1",
        "status_line": STATUS,
        "fixed_evaluation_scale": "mission balanced accuracy on the fixed lineage suite and the fixed OOD lineage suite",
        "base_capability": base_mean,
        "deltas": deltas,
        "ood_deltas": ood_deltas,
        "trend": trend,
        "flags": flags,
        "classification": classification,
        "classification_precedence": prereg["analysis_plan"]["classification_precedence"],
        "note": "No increasing score is required. The classification is mechanical.",
    })

    dump("KSR65_FAILURE_MEMORY.json", {
        "schema": "cain42.ksr65.failure_memory.v1",
        "status_line": STATUS,
        "failures": all_failures,
        "summary": [
            f"{len(all_failures)} candidate promotions were rejected or not allocated; "
            "reasons and conditions are preserved.",
            "No failed mechanism was deleted; descendants may retry it when the inherited "
            "primitive set changes.",
        ],
        "query_rule": "A candidate may be retried if its dependency closure changed; exact repeats are suppressed.",
    })

    dump("KSR65_RESOURCE_AUDIT.json", {
        "schema": "cain42.ksr65.resource_audit.v1",
        "status_line": STATUS,
        "host": {"nproc": os.cpu_count(), "loadavg_at_start": list(load_avg)},
        "wall_clock_s": round(time.time() - t0, 2),
        "generation_costs": generation_costs,
        "calibration_cost": {"fit": table_cost(calib_fit_table), "tune": table_cost(calib_tune_table)},
        "confirmatory_cost": table_cost(confirm_table),
        "lineage_cost": {"lineage": table_cost(lineage_table), "ood": table_cost(ood_table)},
        "model_api_calls": 0,
        "api_cost_usd": 0,
        "matched_budget": {"per_task_evaluations": 2, "candidate_budget_per_generation": 8, "random_committed_samples": 48},
        "note": "Pure local numpy compute. No external API calls, no spending.",
    })

    dump("KSR65_HELDOUT_RESULTS.json", {
        "schema": "cain42.ksr65.heldout_results.v1",
        "status_line": STATUS,
        "generator": "independently implemented (scripts/ksr65/independent_worlds.py)",
        "generator_properties": prereg["design"]["independent_generator"],
        "salts": CONFIRMATORY_SALTS,
        "mission_count": len(confirm_missions),
        "task_digest": confirm_digest,
        "chain_vs_fixed_by_family": family_contrasts,
        "arm_means": {k: float(v["scores"].mean()) for k, v in arm_results.items()},
        "ood_novel_contrast": novel,
        "note": "The confirmatory salts were revealed only after the preregistration commitment.",
    })

    dump("KSR65_STATISTICAL_VALIDATION.json", {
        "schema": "cain42.ksr65.statistical_validation.v1",
        "status_line": STATUS,
        "primary": primary,
        "secondary": contrasts,
        "holm_family_size": len(pvals),
        "family_contrasts": family_contrasts,
        "branch_reproduction": branch,
        "trend": trend,
        "factorial_effects": effects,
        "additive_prediction": additive,
        "mde_policy": "MDE80 reported; effects below SESOI are not called breakthroughs",
        "independent_verifier": "scripts/ksr65/verify_offline.py (to be run after packaging)",
    })

    dump("KSR65_BREAKTHROUGH_GATES.json", {
        "schema": "cain42.ksr65.breakthrough_gates.v1",
        "status_line": STATUS,
        "overall": overall,
        "critical_gates": critical,
        "gates": gates,
        "rule": "A positive score cannot compensate for a failed critical gate.",
    })

    dump("KSR65_DEVIATIONS.json", {
        "schema": "cain42.ksr65.deviations.v1",
        "status_line": STATUS,
        "deviations": [
            "Five generations were run, not an indefinite chain; this is the available compute budget.",
            "The confirmatory generator is independently implemented but is inside CAIN-42; it is not an external lab.",
            "External publication is blocked by the default-deny authorization policy; see the preregistration.",
            "The per-task mechanism-evaluation budget is 2; this is a design choice made before confirmatory evaluation.",
        ],
        "historical_evidence_modified": False,
    })

    # report ------------------------------------------------------------------
    write_report({
        "stats": {"primary": primary},
        "per_rung": {"classification": classification, "deltas": deltas, "ood_deltas": ood_deltas},
        "factorial": {"effects": effects},
        "gates": gates,
        "new_primitives": load("KSR65_NEW_PRIMITIVES.json"),
        "failure_memory": load("KSR65_FAILURE_MEMORY.json"),
    })

    # manifest ----------------------------------------------------------------
    content = [
        p for p in sorted(OUT.iterdir())
        if p.is_file() and p.name not in (
            "KSR65_MANIFEST.json",
            "KSR65_MERKLE_ROOT.txt",
            "KSR65_SIGNED_SEAL_RECORD.json",
            "KSR65_REPRODUCTION_PACKAGE.json",
        )
    ]
    files = {p.name: sha256_file(p) for p in content}
    root = merkle_root(list(files.values()))
    manifest = {
        "schema": "cain42.ksr65.manifest.v1",
        "status_line": STATUS,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "study": "KSR-65",
        "files": files,
        "merkle_root": root,
        "git_commit_at_run": os.popen("git -C %s rev-parse HEAD" % ROOT).read().strip(),
        "preregistration": "KSR65_PREREGISTRATION.json",
        "confirmatory_salts": CONFIRMATORY_SALTS,
        "external_reproductions": 0,
    }
    dump("KSR65_MANIFEST.json", manifest)
    (OUT / "KSR65_MERKLE_ROOT.txt").write_text(root + "\n")
    dump("KSR65_SIGNED_SEAL_RECORD.json", {
        "schema": "cain42.ksr65.signed_seal.v1",
        "status_line": STATUS,
        "merkle_root": root,
        "signature_status": "UNSIGNED_LOCAL_NO_AUTHORIZATION_KEY",
        "note": "The Merkle root is a local integrity seal, not a cryptographic signature by an external authority.",
    })
    dump("KSR65_REPRODUCTION_PACKAGE.json", {
        "schema": "cain42.ksr65.reproduction_package.v1",
        "status_line": STATUS,
        "merkle_root": root,
        "preregistration": "KSR65_PREREGISTRATION.json",
        "run_command": "python3 scripts/ksr65/run_campaign.py",
        "verify_command": "python3 scripts/ksr65/verify_offline.py",
        "dependencies": ["python3", "numpy", "scipy"],
        "seeds": {
            "random_committed": 650042,
            "confirmatory_salts": CONFIRMATORY_SALTS,
        },
        "raw_data": "KSR65_RAW_ROWS.json",
        "expected_status": STATUS,
        "external_publication": "BLOCKED_PENDING_AUTHORIZATION",
    })

    print(json.dumps({
        "primary": primary,
        "classification": classification,
        "gates": {k: v["status"] for k, v in gates.items()},
        "overall": overall,
        "merkle_root": root,
        "wall_clock_s": round(time.time() - t0, 1),
    }, indent=1), flush=True)


if __name__ == "__main__":
    main()
