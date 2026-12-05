#!/usr/bin/env python3
"""KSR-70 Phase 0-2: baseline audit, failure diagnosis and recovery registry."""
from __future__ import annotations

import hashlib
import json
import statistics
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr70"
K68 = ROOT / "artifacts" / "ksr68_controlled_curriculum"
K69 = ROOT / "artifacts" / "ksr69_controlled_curriculum"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def load(p):
    return json.loads(Path(p).read_text())


def write(name, obj):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "baseline_audit").mkdir(exist_ok=True)
    r68 = load(K68 / "rung_registry.json")
    r69 = load(K69 / "rung_registry.json")
    f69 = load(K69 / "failure_registry.json")
    st69 = load(K69 / "statistical_analysis.json")
    so69 = load(K69 / "second_order_improver.json")
    ctrl68 = load(K68 / "control_comparisons.json")
    ctrl69 = load(K69 / "control_comparisons.json")

    rows68 = r68["rungs"]
    rows69 = r69["rungs"]
    gross68 = sum(x["gross_gain"] for x in rows68)
    cost68 = sum(x["cost"] for x in rows68)
    net68 = sum(x["net_cost_adjusted_gain"] for x in rows68)
    failed68 = [x for x in rows68 if x["status"] == "EARNED" and x.get("attempts", 1) > 1]
    c68 = {c["label"]: c for c in ctrl68["contrasts"]}
    c69 = ctrl69["aggregate"]
    counts69 = {}
    for x in rows69:
        counts69[x["status"]] = counts69.get(x["status"], 0) + 1

    audit = {
        "schema": "cain42.ksr70.baseline_audit.v1",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status_line": STATUS,
        "ksr68": {
            "source": "artifacts/ksr68_controlled_curriculum",
            "rungs_total": r68["rungs_total"], "rungs_earned": r68["rungs_earned"],
            "failed_attempts": len(failed68),
            "failed_rungs": [x["rung"] for x in failed68],
            "gross_gain": gross68, "cost": cost68, "net_gain": net68,
            "controls": {k: {"mean_diff": c68[k]["mean_diff"],
                             "ci95": c68[k]["ci95"],
                             "mde80": c68[k]["mde80"],
                             "p": c68[k]["p"], "status": c68[k]["status"]}
                         for k in ("CHAIN_vs_FIRST_ORDER", "CHAIN_vs_RANDOM_FEATURE",
                                   "CHAIN_vs_COMPUTE_MATCHED", "CHAIN_vs_NO_FILTER",
                                   "CHAIN_vs_NO_FILTER_TRANSFER") if k in c68},
            "note": "CHAIN_vs_NO_FILTER and CHAIN_vs_NO_FILTER_TRANSFER are distinct; do not substitute.",
        },
        "ksr69": {
            "source": "artifacts/ksr69_controlled_curriculum",
            "rungs_total": r69["n_slots"],
            "earned_total_in_slots": r69["n_earned_total"],
            "new_earned": r69["n_earned_ksr69"],
            "attempted_new": r69["n_attempted_ksr69"],
            "failed_or_partial": r69["n_failed_or_partial_ksr69"],
            "declined_correct": r69["n_declined_correct"],
            "not_run": r69["n_not_run"],
            "status_counts_101_200": counts69,
            "aggregate_controls": c69,
            "second_order": so69.get("aggregate", {}),
        },
        "merkle_roots": {
            "ksr68_published_bundle": (ROOT / "clawx-site/evidence/ksr68-100-rung-compounding-2026-12-05/MERKLE_ROOT.txt").read_text().strip(),
            "ksr68_working_tree": (K68 / "MERKLE_ROOT.txt").read_text().strip(),
        },
        "external_reproduction": 0,
        "separation": [
            "KSR-68 controlled 100-family curriculum",
            "KSR-69 harder-condition measured lab",
            "concurrent D/F/E consolidation campaign (not merged)",
            "KSR-69 frozen stale 200/200 artifact (not current)",
        ],
    }
    write("baseline_audit/ksr68_ksr69_audit.json", audit)

    # Failure diagnosis for unresolved slots 101-120.
    fail_by_rung = {x["rung"]: x for x in f69.get("failures", [])}
    diagnoses = []
    for x in rows69:
        rung = x["rung"]
        if x["status"] in ("EARNED", "NOT_RUN"):
            continue
        condition = x.get("condition", "unknown")
        detail = fail_by_rung.get(rung, {})
        if condition == "expand":
            cause = "second-order headroom missing: gross gain is high but the frozen first-order arm already finds the feature"
            competing = ["first-order already sufficient", "feature budget too small",
                         "evaluation noise masks a small second-order effect"]
            intervention = "construct a target requiring a feature absent from the first-order set; measure second-order contribution directly"
        elif condition == "nonstationary":
            cause = "frozen adaptation under a distribution shift; stale mechanism is not retired"
            competing = ["change point not detected", "adaptation too slow",
                         "short-term improvement is misleading"]
            intervention = "change-point detector, online adaptation, mechanism retirement, fresh-salt retry"
        elif condition == "conjunctive":
            cause = "single-feature search misses the interaction; composition is not validated"
            competing = ["interaction absent", "composition conflicts", "sample size too small for interaction"]
            intervention = "interaction-aware pair/triple search, compatibility validation, unfamiliar-combination holdout"
        else:
            cause = "no candidate exceeded the distractor threshold; declining is correct"
            competing = ["true absence of signal", "representation too weak", "threshold too strict"]
            intervention = "none unless a new mechanism is proposed; keep visible as correctly declined"
        diagnoses.append({
            "rung": rung, "status": x["status"], "condition": condition,
            "capability_tested": x.get("target_family"),
            "acceptance_failure": detail.get("reason", detail.get("reasons", x.get("reason", []))),
            "gross_gain": detail.get("gross_gain"),
            "second_order_contribution": detail.get("second_order_contribution"),
            "measured_cause": cause, "competing_explanations": competing,
            "intervention": intervention,
            "fresh_data_required": True,
            "expected_cost_units": 640 if condition != "ambiguous" else 0,
            "falsifier": "the intervention fails to produce a held-out gain >= 0.05 with CI>0 and MDE<=0.05",
            "recovery_attempted": False,
            "recovery_status": "CORRECTLY_DECLINED" if x["status"] == "DECLINED_CORRECT" else "NOT_ATTEMPTED",
        })
    write("failure_diagnosis.json", {
        "schema": "cain42.ksr70.failure_diagnosis.v1", "status_line": STATUS,
        "counts": {"unresolved": len(diagnoses),
                   "failed_or_partial": sum(1 for d in diagnoses if d["status"] == "FAIL"),
                   "declined": sum(1 for d in diagnoses if d["status"] == "DECLINED_CORRECT")},
        "diagnoses": diagnoses,
        "policy": "separate interventions by failure mechanism; no universal patch",
    })
    write("recovery_registry.json", {
        "schema": "cain42.ksr70.recovery_registry.v1", "status_line": STATUS,
        "unresolved_count": len(diagnoses),
        "slots": [{"rung": d["rung"], "original_status": d["status"],
                   "condition": d["condition"],
                   "recovery_status": d["recovery_status"],
                   "intervention": d["intervention"],
                   "expected_cost_units": d["expected_cost_units"],
                   "next_experiment": d["intervention"]} for d in diagnoses],
        "note": "Failed attempts remain failed until a fresh-data recovery satisfies the original criteria. Declines remain visible as declines.",
    })
    print(json.dumps({"unresolved": len(diagnoses),
                      "ksr69_counts": counts69,
                      "ksr68_earned": r68["rungs_earned"]}, indent=1))


if __name__ == "__main__":
    main()
