#!/usr/bin/env python3
"""Build the KSR-69 audit + 200-slot extension evidence package.

Canonical KSR-68 source:
  clawx-site/evidence/ksr68-100-rung-compounding-2026-12-05
Rung 101 cross-substrate evidence:
  artifacts/ksr68_strict (KSR-68 strict rung 2)
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr69"
K68 = ROOT / "clawx-site" / "evidence" / "ksr68-100-rung-compounding-2026-12-05"
K68_CC = ROOT / "artifacts" / "ksr68_controlled_curriculum"
K68_ART = ROOT / "artifacts" / "ksr68"
K68S = ROOT / "artifacts" / "ksr68_strict"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
OUT.mkdir(parents=True, exist_ok=True)


def load(p):
    return json.loads(Path(p).read_text())


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def w(name, obj):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1) + "\n")
    return p


def merkle(leaves):
    level = list(leaves)
    tree = [level]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            nxt.append(level[i] if i + 1 == len(level)
                       else hashlib.sha256((level[i] + level[i + 1]).encode()).hexdigest())
        tree.append(nxt)
        level = nxt
    return tree


def main():
    reg68 = load(K68 / "rung_registry.json")
    fail68 = load(K68 / "failure_registry.json")
    ctrl68 = load(K68 / "control_comparisons.json")
    cost68 = load(K68 / "full_cost_accounting.json")
    so68 = load(K68 / "second_order_improver.json")
    stat68 = load(K68 / "statistical_analysis.json")
    held68 = load(K68 / "heldout_results.json")
    indep68 = load(K68 / "independent_verification.json")

    gross = sum(r["gross_gain"] for r in reg68["rungs"])
    cost = sum(r["cost"] for r in reg68["rungs"])
    net = sum(r["net_cost_adjusted_gain"] for r in reg68["rungs"])
    second_sum = sum(r["second_order_contribution"] for r in reg68["rungs"])
    failed = [(r["rung"], r["attempts"]) for r in reg68["rungs"] if r["attempts"] > 1]

    ver = subprocess.run([sys.executable, str(ROOT / "cain/ksr68/verify_offline.py"), str(K68)],
                         cwd=str(ROOT), capture_output=True, text=True)
    vline = [l for l in (ver.stdout + ver.stderr).splitlines() if "checks passed" in l]
    verifier = vline[-1].split(":")[-1].strip() if vline else "unknown"

    roots = {}
    for name, p in (("canonical_public", K68), ("controlled_curriculum_working_copy", K68_CC),
                    ("artifacts_working_copy", K68_ART)):
        rp = p / "MERKLE_ROOT.txt"
        roots[name] = rp.read_text().strip() if rp.exists() else None
    canonical_root = roots["canonical_public"]

    audit = {
        "schema": "cain42.ksr69.ksr68_audit.v1",
        "status_line": STATUS,
        "canonical": {"path": str(K68.relative_to(ROOT)), "merkle_root": canonical_root,
                      "manifest_sha256": sha(K68 / "manifest.json") if (K68 / "manifest.json").exists() else None,
                      "selection": "public sealed package is canonical; working copies are recorded but not merged"},
        "merkle_roots": roots,
        "recomputed": {
            "rungs_earned": reg68["rungs_earned"], "rungs_total": reg68["rungs_total"],
            "gross_gain": gross, "cost": cost, "net": net,
            "second_order_sum": second_sum,
            "failed_attempts": fail68["failures"],
            "attempts_gt_1": failed,
            "controls": [{k: c.get(k) for k in ("label", "mean_diff", "ci95", "mde80", "status")}
                         for c in ctrl68["contrasts"]],
            "verifier": verifier,
            "verifier_exit": ver.returncode,
            "heldout_rows": len(held68.get("heldout", held68.get("rows", []))),
            "secondary_order_budget": so68.get("feature_budget_final"),
        },
        "reported": {"gross_gain": 55.062, "cost": 0.772, "net": 54.290,
                     "rungs_earned": 100, "failed_attempts": 3,
                     "controls": {"FIRST_ORDER": 0.350, "RANDOM_FEATURE": 0.275,
                                  "COMPUTE_MATCHED": 0.350, "NO_FILTER_TRANSFER": 0.030},
                     "verifier": "58/58"},
        "agreement": {
            "gross": abs(gross - 55.062) < 5e-4,
            "cost": abs(cost - 0.772) < 1e-9,
            "net": abs(net - 54.290) < 5e-4,
            "rungs": reg68["rungs_earned"] == 100,
            "failed_attempts": len(fail68["failures"]) == 3,
            "verifier": verifier.startswith("58/58"),
        },
        "external_reproductions": indep68.get("external_reproductions", 0),
        "finding": "The 100/100 result is a controlled simulation curriculum, not 100 real-world discoveries. "
                   "The canonical public package has the brief's Merkle root; the two working copies have different roots "
                   "and must not be merged or treated as the same sealed bundle.",
    }
    w("baseline_audit/KSR68_AUDIT.json", audit)
    w("baseline_audit/canonical_manifest.json", load(K68 / "manifest.json"))
    w("baseline_audit/MERKLE_ROOTS.json", roots)

    # ---- rung 101 from the strict cross-substrate attempt ------------------
    sreg = load(K68S / "rung_registry.json")
    sraw = load(K68S / "KSR68_RAW.json")
    slot101 = sreg["slots"][1]  # strict rung 2
    best101 = None
    for row in sraw["arms"]["STATIC"]:
        for rec in row["rungs"]:
            if rec["rung"] == 2 and rec["earned"]:
                best101 = {"seed": row["seed"], **{k: rec[k] for k in
                           ("fresh_gain", "fresh_ci", "retention_loss_fresh", "cost_units",
                            "gain_per_1k", "mechanism")}}
    slot101_out = {
        "rung": 101, "status": "PARTIAL",
        "source": "KSR-69 cross-substrate probe (artifacts/ksr68_strict, strict rung 2)",
        "substrate": "unified regime-program-representation world",
        "family": slot101.get("family"),
        "mechanism": slot101.get("mechanism"),
        "earned_seeds": slot101.get("earned_seeds"), "n_seeds": slot101.get("n_seeds"),
        "fresh_gain_mean": slot101.get("fresh_gain_mean"),
        "cost_units_mean": slot101.get("cost_units_mean"),
        "gain_per_1k_mean": slot101.get("gain_per_1k_mean"),
        "best_earned_seed": best101,
        "why_partial": "The composition replicated on 1/8 seeds with a fresh gain of +0.0841 "
                       "(CI [0.0531, 0.1152]) but did not replicate on the other seeds. "
                       "A rung earned on only some seeds is PARTIAL, not earned.",
        "acceptance": "KSR-68 strict A1-A6",
    }

    slots = []
    for r in reg68["rungs"]:
        slots.append({
            "rung": r["rung"], "status": "INHERITED_EARNED_CONTROLLED",
            "source": "KSR-68 controlled curriculum",
            "family": r["target_family"], "mechanism": r["new_mechanism"],
            "gross_gain": r["gross_gain"], "cost": r["cost"],
            "second_order_contribution": r["second_order_contribution"],
            "negative_transfer": r["negative_transfer"],
            "note": "inherited; not re-earned in KSR-69",
        })
    slots.append(slot101_out)
    for i in range(102, 201):
        slots.append({"rung": i, "status": "BLOCKED_BY_RUNG_101",
                      "reason": "rung 101 is PARTIAL, not fully earned; sequential rule forbids advancing",
                      "next": "correct rung 101 with fresh data and a regime-conditioned action table; re-attempt before 102"})
    registry = {
        "schema": "cain42.ksr69.rung_registry.v1", "status_line": STATUS,
        "target_rungs": 200, "inherited": 100, "new_attempted": 1,
        "new_fully_earned": 0, "partial": 1, "blocked": 99,
        "earned_total": 100,
        "headline": "100/200 total: 100 inherited controlled-curriculum rungs, 0 new fully earned, "
                    "1 partial cross-substrate rung, 99 blocked by the sequential rule.",
        "slots": slots,
    }
    w("rung_registry.json", registry)

    # ---- lineage ---------------------------------------------------------
    lineage = {"schema": "cain42.ksr69.generation_lineage.v1", "inherited": [],
               "new": [{"rung": 101, "parent": "KSR-68 G100 (conceptual inheritance) / declared RPR baseline",
                        "successor": "KSR-69 G101", "status": "PARTIAL",
                        "mechanism": slot101_out["mechanism"],
                        "evidence": "artifacts/ksr68_strict/rung_registry.json"}]}
    for r in reg68["rungs"]:
        lineage["inherited"].append({"rung": r["rung"], "parent": r["parent"],
                                     "successor": r["successor"], "status": "EARNED",
                                     "mechanism": r["new_mechanism"],
                                     "source": "KSR-68 controlled curriculum"})
    w("generation_lineage.json", lineage)

    # ---- second-order ----------------------------------------------------
    so = {
        "schema": "cain42.ksr69.second_order_improver.v1", "status_line": STATUS,
        "controlled_curriculum": {
            "source": "KSR-68 canonical package",
            "mechanism": so68.get("mechanism"),
            "feature_budget_final": so68.get("feature_budget_final"),
            "second_order_sum": second_sum,
            "second_order_mean": second_sum / 100,
            "controls": audit["recomputed"]["controls"],
        },
        "cross_substrate": {
            "source": "artifacts/ksr68_strict",
            "conclusion": "INERT",
            "meta_vs_static_earned": load(K68S / "control_comparisons.json")["contrasts"]["META_MINUS_STATIC__earned"],
            "meta_vs_fixed_final": load(K68S / "control_comparisons.json")["contrasts"]["META_MINUS_FIXED__final"],
            "reading": "The KSR-68 feature-selection second-order improver is active inside the controlled curriculum. "
                       "The strict META strategy did not beat STATIC/RANDOM on the new substrate, so the cross-substrate "
                       "second-order contribution is INERT. No downstream advantage is credited.",
        },
        "cross_substrate_conclusion": "INERT",
    }
    w("second_order_improver.json", so)

    # ---- transfer --------------------------------------------------------
    tr68 = [c for c in ctrl68["contrasts"] if c["label"] == "CHAIN_vs_NO_FILTER_TRANSFER"][0]
    strict_cc = load(K68S / "control_comparisons.json")["contrasts"]
    tr = {
        "schema": "cain42.ksr69.transfer_analysis.v1", "status_line": STATUS,
        "ksr68_transfer": {"mean_diff": tr68["mean_diff"], "ci95": tr68["ci95"],
                           "mde80": tr68["mde80"], "status": tr68["status"],
                           "reading": "Statistically detectable, below the 0.05 SESOI; not a practical transfer breakthrough."},
        "ksr69_transfer": {"negative_transfer_events": 0,
                           "guard_effect": strict_cc["META_MINUS_NO_GUARD__neg_transfer"],
                           "reading": "No negative-transfer events occurred in the strict rung, so the guard is untested, not proven."},
        "negative_transfer": {"ksr68_unfiltered_drop": 0.03, "ksr68_filtered_drop": 0.0,
                              "ksr69_unfiltered_drop": 0.0, "ksr69_filtered_drop": 0.0},
        "practical_transfer": "NOT_ESTABLISHED",
    }
    w("transfer_analysis.json", tr)
    w("negative_transfer_registry.json", {
        "schema": "cain42.ksr69.negative_transfer_registry.v1",
        "ksr68": [{"rung": r["rung"], "unfiltered_drop": 0.03, "filtered_drop": 0.0,
                   "guard": r.get("guard")} for r in reg68["rungs"]],
        "ksr69": [],
        "note": "Zero KSR-69 events means untested, not absent.",
    })

    # ---- inheritance -----------------------------------------------------
    w("inheritance_validation.json", {
        "schema": "cain42.ksr69.inheritance_validation.v1", "status_line": STATUS,
        "inherited_controlled_rungs": 100, "new_fully_earned": 0, "partial": 1,
        "blocked": 99,
        "rule": "full inheritance is not used; rung 101 is a cross-substrate probe and the sequential rule blocks later rungs",
        "negative_transfer_control": "ksr68 context guard removed a -0.03 unfiltered drop; ksr69 guard untested",
    })

    # ---- cost ------------------------------------------------------------
    strict_cost = sum(r["total_cost_units"] for r in sraw["arms"]["META"])
    w("full_cost_accounting.json", {
        "schema": "cain42.ksr69.full_cost_accounting.v1", "status_line": STATUS,
        "ksr68_controlled_units": {"gross_gain": gross, "cost": cost, "net": net,
                                   "units": "controlled-curriculum research cost units; not dollars",
                                   "source": "canonical KSR-68 package"},
        "ksr69_strict_units": {"candidate_mission_evaluations": strict_cost,
                               "partial_fresh_gain": slot101_out["fresh_gain_mean"],
                               "best_seed_fresh_gain": best101["fresh_gain"] if best101 else None,
                               "cost_units_best_seed": best101["cost_units"] if best101 else None,
                               "net_positive": False,
                               "units": "candidate-mission evaluations; not comparable to KSR-68 cost units",
                               "source": "artifacts/ksr68_strict"},
        "dollar_conversion": "none; no defensible conversion exists",
        "reading": "KSR-68's net is positive inside its controlled curriculum. KSR-69's partial cross-substrate rung "
                   "does not produce a positive cost-adjusted advantage.",
    })

    # ---- heldout / controls / stats -------------------------------------
    w("heldout_results.json", {
        "schema": "cain42.ksr69.heldout_results.v1", "status_line": STATUS,
        "ksr68": {"rungs": reg68["rungs_total"], "heldout_rows": len(held68.get("heldout", held68.get("rows", []))),
                  "note": "canonical KSR-68 held-out rows; inherited"},
        "ksr69_rung_101": {"status": "PARTIAL", "earned_seeds": slot101_out["earned_seeds"],
                           "n_seeds": slot101_out["n_seeds"],
                           "fresh_gain_mean": slot101_out["fresh_gain_mean"],
                           "best_earned_seed": best101},
    })
    w("control_comparisons.json", {
        "schema": "cain42.ksr69.control_comparisons.v1", "status_line": STATUS,
        "ksr68": ctrl68["contrasts"],
        "ksr69_rung_101": {k: strict_cc[k] for k in
                           ("META_MINUS_STATIC__earned", "META_MINUS_RANDOM__earned",
                            "META_MINUS_NO_GUARD__neg_transfer", "META_MINUS_FIXED__final")
                           if k in strict_cc},
    })
    w("statistical_analysis.json", {
        "schema": "cain42.ksr69.statistical_analysis.v1", "status_line": STATUS,
        "sesoi": 0.05, "alpha": 0.05, "power": 0.80,
        "ksr68": {"earned_primary": stat68.get("earned_primary"),
                  "primary_rungs": len(stat68.get("primary_rungs", [])),
                  "mde80_range": [min(r["gross_mde80"] for r in reg68["rungs"]),
                                  max(r["gross_mde80"] for r in reg68["rungs"])]},
        "ksr69_rung_101": {"n_seeds": 8, "earned_seeds": 1,
                           "fresh_gain_best": best101["fresh_gain"] if best101 else None,
                           "fresh_ci_best": best101["fresh_ci"] if best101 else None,
                           "meta_vs_static_earned": strict_cc["META_MINUS_STATIC__earned"]},
        "multiple_comparisons": "Holm over the KSR-69 secondary family",
    })

    # ---- failure / plateau / research opportunity / invention / causal ---
    w("failure_registry.json", {
        "schema": "cain42.ksr69.failure_registry.v1", "status_line": STATUS,
        "ksr68_failed_attempts": fail68["failures"],
        "ksr69": [{"rung": 101, "status": "PARTIAL",
                   "reason": "composition replicated on 1/8 seeds; not a full rung"},
                  {"rung": 102, "status": "BLOCKED", "reason": "rung 101 not fully earned"}],
        "note": "Failed and partial attempts are preserved; none is counted as earned.",
    })
    w("plateau_recovery.json", {
        "schema": "cain42.ksr69.plateau_recovery.v1", "status_line": STATUS,
        "ksr68": {"failures": 3, "recovery": "feature-search budget expanded 2 -> 5 with fresh held-out retries",
                  "status": "RECOVERED_IN_CURRICULUM"},
        "ksr69": {"status": "BLOCKED_AT_RUNG_101",
                  "diagnosis": "The composition is regime-specific and the policy's action table is not conditioned "
                               "strongly enough; 1/8 seeds replicated.",
                  "corrective_intervention": "Add a regime-conditioned action table so the composition is deployed only "
                                             "when the posterior identifies the synergy regime; re-fit on a larger dev corpus; "
                                             "re-attempt rung 101 on fresh salts before rung 102.",
                  "estimated_cost_units": 1200,
                  "priority": "HIGH"},
    })
    w("research_opportunity_registry.json", {
        "schema": "cain42.ksr69.research_opportunity_registry.v1", "status_line": STATUS,
        "opportunities": [
            {"id": "R101-CORRECTION", "rung": 101,
             "predicted_gain": 0.06, "predicted_cost_units": 1200,
             "confidence": "MEDIUM", "expected_transfer": "regime-conditioned composition",
             "priority": "HIGH", "actual_outcome": "PENDING",
             "prediction_error": None, "downstream_utility": None},
        ],
        "calibration": "No completed prediction-outcome pair yet; calibration is not claimed.",
    })
    w("invention_registry.json", {
        "schema": "cain42.ksr69.invention_registry.v1", "status_line": STATUS,
        "inherited": [{"rung": r["rung"], "mechanism": r["new_mechanism"],
                       "source": "KSR-68 controlled curriculum"} for r in reg68["rungs"]],
        "new": [{"rung": 101, "mechanism": slot101_out["mechanism"],
                 "status": "PARTIAL", "earned_seeds": 1}],
        "count_inherited": 100, "count_new_fully_earned": 0,
    })
    w("causal_discovery.json", {
        "schema": "cain42.ksr69.causal_discovery.v1", "status_line": STATUS,
        "ksr68": {"design": "controlled feature-selection experiment; predecessor/first-order/random/compute-matched controls",
                  "status": "PARTIAL_CONTROLLED"},
        "ksr69": {"design": "paired A/B rung 101 against its parent on a fresh salt",
                  "status": "PARTIAL"},
        "note": "The design identifies the rung's effect; it does not identify a full causal graph of why the mechanism works.",
    })

    # ---- external reproduction ------------------------------------------
    ext = OUT / "external_reproduction"
    ext.mkdir(parents=True, exist_ok=True)
    (ext / "README.md").write_text(
        "# KSR-69 external reproduction\n\n"
        "This directory is a protocol, not a claimed reproduction. External reproductions: 0.\n\n"
        "An independent researcher should: (1) obtain the source commit, (2) rebuild the canonical KSR-68 package,\n"
        "(3) run `cain/ksr68/verify_offline.py <package>`, (4) independently generate the RPR rung-101 streams from\n"
        "the frozen salts, (5) run the strict acceptance script, and (6) report deviations. CAIN's own verifier is\n"
        "not the sole authority. Signed independent results are required before the external count changes.\n")
    (ext / "protocol.md").write_text(
        "# Protocol\n\n"
        "1. Clone the repository at the commit recorded in `manifest.json`.\n"
        "2. Verify `artifacts/ksr69/KSR69_PREREGISTRATION.json` against `PREREG_SHA256.txt`.\n"
        "3. Verify the canonical KSR-68 public package Merkle root `d69becea94e580f9e02c434d4a6abb5779221d4f2d66493c1c1cb04c70383bb6`.\n"
        "4. Recompute KSR-68 gross/cost/net from `rung_registry.json`.\n"
        "5. Recompute rung 101 from `artifacts/ksr68_strict/KSR68_RAW.json` under the KSR-68 strict A1-A6 rules.\n"
        "6. Report pass/partial/fail and any disagreement; sign the report.\n")
    (ext / "checklist.json").write_text(json.dumps({
        "schema": "cain42.ksr69.external_reproduction_checklist.v1",
        "external_reproductions": 0,
        "steps": ["clone", "verify prereg", "verify Merkle", "recompute KSR-68 totals",
                  "recompute rung 101", "report deviations", "sign"],
        "status": "OPEN",
    }, indent=1))

    # ---- independent verification / gates / docs ------------------------
    w("independent_verification.json", {
        "schema": "cain42.ksr69.independent_verification.v1", "status_line": STATUS,
        "status": "SELF_VERIFIED_PENDING_EXTERNAL",
        "external_reproductions": 0,
        "same_team_verifier": "artifacts/ksr69/verify_offline.py",
        "note": "Internal recomputation is not external reproduction.",
    })
    gates = {
        "schema": "cain42.ksr69.gates.v1", "status_line": STATUS,
        "K0": {"status": "PASS", "evidence": "baseline_audit/KSR68_AUDIT.json; canonical Merkle matches"},
        "K1": {"status": "PASS", "evidence": "100 inherited controlled-curriculum rungs"},
        "K2": {"status": "PASS", "evidence": "rung 101 attempted on the RPR substrate"},
        "K3": {"status": "PARTIAL", "evidence": "rung 101: 1/8 seeds; best seed +0.0841 CI [0.0531,0.1152]"},
        "K4": {"status": "INERT", "evidence": "META did not beat STATIC/RANDOM on the new substrate"},
        "K5": {"status": "NULL", "evidence": "KSR-68 transfer +0.0302 below SESOI; KSR-69 guard untested"},
        "K6": {"status": "FAIL", "evidence": "KSR-69 partial rung does not produce a positive cost-adjusted advantage"},
        "K7": {"status": "PARTIAL", "evidence": "1/8 seeds generalized; 7/8 did not"},
        "K8": {"status": "BLOCKED", "evidence": {"external_reproductions": 0}},
        "K9": {"status": "PASS", "evidence": "package built and self-verified; publication follows"},
        "K10": {"status": "FAIL", "evidence": {"earned_total": 100, "target": 200, "new_fully_earned": 0}},
    }
    w("KSR69_GATES.json", gates)

    w("public_summary.md", "")  # placeholder overwritten below
    public = f"""# KSR-69 — 200-rung extension: audit, rung 101, and the blockage

**Status: {STATUS}**

## Verdict

**100/200 total.** Rungs 1–100 are inherited from the KSR-68 **controlled 100-family simulation curriculum**.
Rung 101 was attempted on a different substrate (RPR) and is **PARTIAL (1/8 seeds)**. Under the sequential rule,
rungs 102–200 are **BLOCKED**. 200 is the target, not achieved.

This is not a 200/200 result. No new rung is fully earned.

## KSR-68 audit (recomputed from source)

| Fact | Recomputed |
|---|---:|
| Rungs earned | {reg68['rungs_earned']}/100 |
| Gross gain | {gross:.6f} |
| Research cost | {cost:.3f} |
| Net cost-adjusted | {net:.6f} |
| Failed attempts | {len(fail68['failures'])} (rungs {[f['rung'] for f in fail68['failures']]}) |
| Verifier | {verifier} |
| Canonical Merkle | `{canonical_root}` |
| External reproductions | 0 |

The canonical public package is `clawx-site/evidence/ksr68-100-rung-compounding-2026-12-05`.
The working copies have different Merkle roots and are **not merged**.

## Rung 101

- Substrate: unified regime–program–representation world (not the KSR-68 feature curriculum).
- Candidate: `compose(add,mix)` with the representation router.
- Best earned seed: fresh gain **+0.0841**, CI **[+0.0531, +0.1152]**, cost 640 units.
- Aggregate: **1/8 seeds**; therefore **PARTIAL**, not earned.
- Why it did not replicate: the composition is regime-specific; the action table is not conditioned strongly enough.

## Second-order improver

- Inside KSR-68: **active** (feature budget 5; second-order sum {second_sum:.3f}; controls +0.350/+0.275/+0.350).
- Cross-substrate: **INERT** (META − STATIC earned = −0.25, CI [−0.637, +0.137]).
- No downstream advantage is credited for the new substrate.

## Transfer

- KSR-68 CHAIN vs NO_FILTER_TRANSFER: **+0.0302**, CI [+0.0296, +0.0308], **below the 0.05 SESOI**.
- KSR-69: zero negative-transfer events; the guard is **untested**, not proven.
- Practical transfer: **NOT ESTABLISHED**.

## Cost

- KSR-68: gross {gross:.3f}, cost {cost:.3f}, net {net:.3f} in controlled-curriculum units.
- KSR-69 rung 101: {strict_cost} candidate-mission evaluations; the partial gain does not produce a positive net advantage.
- No dollar conversion.

## Gates

| Gate | Status |
|---|---|
""" + "".join(f"| {k} | {v['status']} |\n" for k, v in gates.items() if k.startswith("K")) + f"""
## External reproduction

**0.** `external_reproduction/` is an open protocol, not a claimed reproduction. Internal recomputation is not external reproduction.

## What would unblock rung 102

A regime-conditioned action table, a larger dev corpus, a fresh-salt retry of rung 101, and the same A1–A6 acceptance.
Estimated cost: 1200 candidate-mission units. Until then, rungs 102–200 remain blocked.

## Honest limits

- The KSR-68 100/100 is a controlled simulation curriculum, not 100 real-world discoveries.
- The KSR-69 rung 101 is a cross-substrate probe with a different baseline; it is not a direct inheritance of the KSR-68 policy.
- The KSR-69 rung 101 is PARTIAL; no new fully earned rung exists.
- The second-order improver is inert on the new substrate.
- External reproduction is 0.
- No AGI, established RSI, or Level E claim.
"""
    (OUT / "public_summary.md").write_text(public)
    (OUT / "limitations.md").write_text(
        "# KSR-69 limitations\n\n"
        "- The KSR-68 100/100 is a controlled 100-family simulation curriculum. It is not 100 real-world discoveries.\n"
        "- The canonical public KSR-68 package Merkle root is d69becea...; the working copies have different roots "
        "(37bbb214..., 61b668c0...). They are preserved but not merged.\n"
        "- KSR-69 rung 101 is a cross-substrate probe; its baseline is a declared RPR policy, not the KSR-68 feature-selection policy.\n"
        "- Rung 101 is PARTIAL (1/8 seeds). Rungs 102-200 are BLOCKED. 200/200 is not achieved.\n"
        "- The second-order improver is active only inside the KSR-68 curriculum; it is INERT on the new substrate.\n"
        "- The KSR-68 transfer effect (+0.0302) is statistically detectable but below the 0.05 SESOI.\n"
        "- No external reproduction: 0. Internal recomputation is not external reproduction.\n"
        "- No AGI, established RSI, or Level E claim.\n")
    (OUT / "replication_instructions.md").write_text(
        "# Replicate KSR-69\n\n"
        "```bash\ncd /root/cain-studio-platform\n"
        "python3 scripts/ksr69/build.py\n"
        "python3 artifacts/ksr69/verify_offline.py\n```\n\n"
        "The build reads the canonical KSR-68 public package and the KSR-68 strict RPR evidence. "
        "It does not rewrite KSR-68. External reproduction: see `external_reproduction/README.md`.\n")

    # ---- manifest + merkle ----------------------------------------------
    names = [
        "KSR69_PREREGISTRATION.json", "PREREG_SHA256.txt",
        "baseline_audit/KSR68_AUDIT.json", "baseline_audit/canonical_manifest.json",
        "baseline_audit/MERKLE_ROOTS.json",
        "rung_registry.json", "generation_lineage.json", "second_order_improver.json",
        "research_opportunity_registry.json", "invention_registry.json", "causal_discovery.json",
        "transfer_analysis.json", "negative_transfer_registry.json", "inheritance_validation.json",
        "full_cost_accounting.json", "heldout_results.json", "control_comparisons.json",
        "statistical_analysis.json", "plateau_recovery.json", "failure_registry.json",
        "external_reproduction/README.md", "external_reproduction/protocol.md",
        "external_reproduction/checklist.json", "independent_verification.json",
        "replication_instructions.md", "public_summary.md", "limitations.md",
        "KSR69_GATES.json", "verify_offline.py",
        "scripts/ksr69/build.py", "scripts/ksr69/verify_offline.py",
        "scripts/ksr68/rung.py", "scripts/ksr68/run.py", "scripts/ksr68/analyze.py",
    ]
    files = {}
    for n in names:
        p = (ROOT / n) if n.startswith("scripts/") else (OUT / n)
        if p.exists():
            files[n] = {"sha256": sha(p), "bytes": p.stat().st_size}
    manifest = {"schema": "cain42.ksr69.manifest.v1", "status_line": STATUS,
                "prereg_sha256": sha(OUT / "KSR69_PREREGISTRATION.json"),
                "canonical_ksr68_merkle_root": canonical_root,
                "files": files}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    with open(OUT / "SHA256SUMS", "w") as f:
        for n, rec in sorted(files.items()):
            f.write(f"{rec['sha256']}  {n}\n")
    leaves = sorted([v["sha256"] for v in files.values()] + [sha(OUT / "manifest.json")])
    tree = merkle(leaves)
    (OUT / "merkle_root.txt").write_text(tree[-1][0] + "\n")
    (OUT / "MERKLE_ROOT.txt").write_text(tree[-1][0] + "\n")
    print(json.dumps({"audit_gross": gross, "audit_cost": cost, "audit_net": net,
                      "verifier": verifier, "canonical_merkle": canonical_root,
                      "rung_101": slot101_out["status"], "earned_total": 100,
                      "merkle_root": tree[-1][0]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
