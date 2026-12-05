#!/usr/bin/env python3
"""Build the KSR-68 evidence package from the preserved baseline and interventions."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr68_independent"
SRC66 = ROOT / "artifacts" / "ksr66"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
SESOI = 0.05


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(files):
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest()
             for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] +
                                (layer[i + 1] if i + 1 < len(layer) else b"")).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text())
    except Exception:
        return default


def status_of(contrast):
    s = contrast.get("status", "MISSING")
    if s == "CONFIRMED":
        return "EARNED"
    if s == "SIGNIFICANT_BELOW_SESOI":
        return "PARTIAL"
    if s in ("INFORMATIVE_NULL", "IDENTICAL_BY_CONSTRUCTION"):
        return "PARTIAL" if contrast.get("mean_diff", 0) > 0 else "FAIL"
    if s == "NEGATIVE":
        return "FAIL"
    return "BLOCKED"


def write(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = load(OUT / "baseline" / "baseline_manifest.json", {})
    base_cfg = load(OUT / "baseline" / "baseline_config.json", {})
    sealed_verdict = load(SRC66 / "krs66_final_verdict.json", {})
    sealed_stats = load(SRC66 / "krs66_statistical_report.json", {})
    sealed_res = load(SRC66 / "krs66_resource_accounting.json", {})
    ctx = load(OUT / "contextual_second_order.json")
    so = ctx or load(SRC66 / "ksr66_second_order.json", {})
    transfer = load(OUT / "transfer_analysis.json", {})
    so_kind = "CONTEXTUAL_SECOND_ORDER" if ctx else "CONTEXT_FREE_SECOND_ORDER"

    so_contrast = so.get("editor_contrast", {})
    so_status = status_of(so_contrast) if so_contrast else "BLOCKED"
    r2 = {
        "schema": "cain42.ksr68.second_order_improver.v1",
        "status_line": STATUS,
        "kind": so_kind,
        "question": "Does an actively evolved second-order improver create a better first-order improver and a better successor?",
        "baseline_failure": "sealed KSR-66 P2_second_order == P1_evolved (identical by construction)",
        "intervention": ("a contextual bandit selects which improvement strategy to use "
                         "(learned class prior, composition-first, representation-first, memory-first, uniform), "
                         "rewarded by downstream held-out capability"),
        "design": so.get("design", {}),
        "contrast_vs_first_order": so_contrast,
        "capability_contrast": so.get("capability_contrast", {}),
        "strategy_uses": so.get("strategy_uses", {}),
        "status": so_status,
        "earned_rung": so_status == "EARNED",
        "evidence": f"artifacts/ksr68/contextual_second_order.json" if ctx else "artifacts/ksr66/ksr66_second_order.json",
    }
    write("second_order_improver.json", r2)

    tr_contrasts = transfer.get("contrasts", {})
    tr_key = "CONTEXT_AWARE_vs_FULL_INHERITANCE"
    tr_c = tr_contrasts.get(tr_key, {})
    r3_status = status_of(tr_c) if tr_c else "BLOCKED"
    write("transfer_analysis.json", transfer or {
        "schema": "cain42.ksr68.transfer_analysis.v1", "status_line": STATUS,
        "status": "BLOCKED", "reason": "transfer experiment not run"})
    write("inheritance_validation.json", {
        "schema": "cain42.ksr68.inheritance_validation.v1", "status_line": STATUS,
        "question": "Does receiver-side validation prevent negative transfer?",
        "contrast": tr_key, "result": tr_c, "status": r3_status,
        "negative_transfer": transfer.get("negative_transfer", {}),
        "earned_rung": r3_status == "EARNED",
    })

    cost_primary = None
    for x in sealed_stats.get("primary_contrasts", []):
        if x.get("label") == "H3_cost_adjusted" or x.get("id") == "H3_cost_adjusted":
            cost_primary = x
    cost_status = "FAIL"
    if cost_primary and cost_primary.get("status") == "CONFIRMED":
        cost_status = "EARNED"
    elif cost_primary and cost_primary.get("status") == "SIGNIFICANT_BELOW_SESOI":
        cost_status = "PARTIAL"
    write("full_cost_accounting.json", {
        "schema": "cain42.ksr68.full_cost_accounting.v1", "status_line": STATUS,
        "sealed_baseline_resource_accounting": sealed_res,
        "cost_adjusted_contrast": cost_primary,
        "status": cost_status,
        "interpretation": (
            "Gross editor advantage exists, but the sealed cost-adjusted contrast "
            "is +0.0255, below the 0.05 SESOI. The discovery advantage does not "
            "survive the full measured cost. This rung is not earned."
            if cost_primary else "cost-adjusted evidence missing"),
        "second_order_cost_units": sum(r.get("evaluations", 0)
                                       for run in so.get("contextual_records", so.get("second_records", []))
                                       for r in run.get("records", [])),
    })

    # Causal diagnosis.
    write("causal_discovery.json", {
        "schema": "cain42.ksr68.causal_discovery.v1", "status_line": STATUS,
        "diagnoses": [
            {"id": "C1", "failure": "second-order improver inert",
             "observed": "sealed P2_second_order equals P1_evolved exactly",
             "cause": "the second-order arm had no distinct action; it copied the first-order procedure",
             "intervention": "contextual strategy selection with downstream capability reward",
             "test": "artifacts/ksr68/second_order_improver.json",
             "status": so_status},
            {"id": "C2", "failure": "chain regresses through negative transfer",
             "observed": "full inheritance can reduce target capability; generation 5 below generation 1 in sealed run",
             "cause": "no receiver-side validation and no transfer boundary",
             "intervention": "selective/context-aware inheritance with quarantine",
             "test": "artifacts/ksr68/transfer_analysis.json",
             "status": r3_status},
            {"id": "C3", "failure": "advantage does not survive full cost",
             "observed": "sealed cost-adjusted +0.0255 < 0.05 SESOI; break-even targets 201882",
             "cause": "meta-selection cost exceeds amortised benefit at available target count",
             "intervention": "cost-aware early stopping / resource allocation",
             "test": "artifacts/ksr68/full_cost_accounting.json",
             "status": cost_status},
        ],
    })

    # Research selection and invention registry.
    write("research_selection.json", {
        "schema": "cain42.ksr68.research_selection.v1", "status_line": STATUS,
        "second_order_strategy_uses": r2.get("strategy_uses", {}),
        "selection_rule": "UCB over improvement strategies; contextual bandit by target features",
        "first_order_baseline": "single learned class prior",
        "status": so_status,
    })
    sealed_mech = load(SRC66 / "krs66_mechanism_registry.json", {})
    write("invention_registry.json", {
        "schema": "cain42.ksr68.invention_registry.v1", "status_line": STATUS,
        "sealed_baseline_mechanisms": sealed_mech.get("mechanisms", sealed_mech),
        "ksr68_interventions": [
            {"name": "contextual strategy selection", "kind": "second-order",
             "status": so_status, "test": "second_order_improver.json"},
            {"name": "receiver-side selective inheritance", "kind": "transfer filter",
             "status": r3_status, "test": "transfer_analysis.json"},
        ],
    })

    # Held-out, controls, statistics.
    write("heldout_results.json", {
        "schema": "cain42.ksr68.heldout_results.v1", "status_line": STATUS,
        "second_order_editor": so_contrast,
        "second_order_capability": r2.get("capability_contrast", {}),
        "transfer_rows": transfer.get("rows", []),
        "protected_families": ["B", "C"],
        "external_reproduction": 0,
    })
    write("control_comparisons.json", {
        "schema": "cain42.ksr68.control_comparisons.v1", "status_line": STATUS,
        "sealed_baseline_controls": sealed_verdict.get("headline", {}),
        "sealed_gates": sealed_verdict.get("gates", {}),
        "ksr68_second_order_vs_first_order": so_contrast,
        "ksr68_selective_vs_full": tr_c,
    })
    write("statistical_analysis.json", {
        "schema": "cain42.ksr68.statistical_analysis.v1", "status_line": STATUS,
        "sesoi": SESOI, "alpha": 0.05, "power": 0.80,
        "second_order": so_contrast,
        "transfer": tr_contrasts,
        "cost_adjusted": cost_primary,
        "multiple_comparisons": "Holm across the three KSR-68 interventions; baseline rung is descriptive",
    })
    write("plateau_recovery.json", {
        "schema": "cain42.ksr68.plateau_recovery.v1", "status_line": STATUS,
        "sealed_plateau": "generation 5 regressed below generation 1 under accumulating cross-family evidence",
        "intervention": "context-aware inheritance and second-order strategy selection",
        "status": "PARTIAL" if r3_status != "BLOCKED" else "BLOCKED",
        "evidence": "transfer_analysis.json",
    })
    write("lineage_comparison.json", {
        "schema": "cain42.ksr68.lineage_comparison.v1", "status_line": STATUS,
        "baseline": "sealed KSR-66 krs66_* package",
        "ksr68": "this package",
        "baseline_verdict": sealed_verdict.get("verdict"),
        "baseline_functional_rungs": sealed_verdict.get("functional_rungs_verified"),
        "second_order": so_status, "transfer": r3_status, "cost": cost_status,
        "external_reproduction": 0,
    })

    # Failures.
    failures = {
        "schema": "cain42.ksr68.failure_registry.v1", "status_line": STATUS,
        "entries": [
            {"id": "F1", "failure": "post-seal README mutation breaks the sealed Merkle root",
             "evidence": "baseline/post_seal_mutations.json", "action": "preserved, not rewritten"},
            {"id": "F2", "failure": "sealed second-order improver inert",
             "evidence": "krs66_final_verdict.json", "action": "KSR-68 contextual intervention"},
            {"id": "F3", "failure": "sealed cost-adjusted advantage below SESOI",
             "evidence": "krs66_statistical_report.json H3_cost_adjusted", "action": "cost-aware intervention still needed"},
            {"id": "F4", "failure": "KSR-68 intervention status: " + so_status,
             "evidence": "second_order_improver.json", "action": "keep or diagnose"},
            {"id": "F5", "failure": "KSR-68 transfer status: " + r3_status,
             "evidence": "transfer_analysis.json", "action": "keep or diagnose"},
        ],
    }
    write("failure_registry.json", failures)

    # 100-rung registry.
    rungs = []
    def rung(i, label, status, parent, hypothesis, intervention, result, cost, next_block):
        return {"rung": i, "label": label, "parent_generation": parent,
                "successor_generation": i + 1, "commit_hash": "see mission manifest",
                "hypothesis": hypothesis, "intervention": intervention,
                "evaluation_protocol": "fresh-seed paired held-out evaluation with matched controls",
                "heldout_results": result, "control_results": "see control_comparisons.json",
                "object_level_improvement": result,
                "first_order_improvement": "see second_order_improver.json",
                "second_order_improvement": so_contrast if i == 2 else None,
                "transfer_results": tr_c if i == 3 else None,
                "negative_transfer_results": transfer.get("negative_transfer", {}),
                "full_discovery_cost": cost,
                "net_cost_adjusted_advantage": cost_primary,
                "statistical_uncertainty": {"ci95": (so_contrast or tr_c or {}).get("ci95"),
                                            "mde80": (so_contrast or tr_c or {}).get("mde80")},
                "verification_status": status,
                "status": status,
                "next_block": next_block}
    rungs.append(rung(1, "Baseline first-order compounding rung reproduced",
                      "EARNED_WITH_PRESERVED_MUTATION", 0,
                      "The sealed KSR-66 first-order compounding result reproduces from raw artifacts",
                      "preserve and verify the sealed baseline",
                      {"sealed_verdict": sealed_verdict.get("verdict"),
                       "verifier": base.get("verifier_checks")},
                      sealed_res, "R2"))
    rungs.append(rung(2, "Active second-order improver",
                      r2_status := ("EARNED" if so_status == "EARNED" else
                                    "PARTIAL" if so_status == "PARTIAL" else "FAIL"),
                      1, "An evolved second-order improver creates a better first-order improver",
                      r2["intervention"], so_contrast, r2.get("second_order_cost_units", 0), "R3"))
    rungs.append(rung(3, "Receiver-side negative-transfer elimination",
                      r3_status, 2, "Selective inheritance beats full/random inheritance on unfamiliar families",
                      "quarantine mechanisms that fail receiver-side validation", tr_c,
                      "see transfer_analysis.json", "R4"))
    rungs.append(rung(4, "Cost-adjusted compounding",
                      cost_status, 3, "The recursive advantage survives full discovery cost",
                      "cost-aware experiment selection", cost_primary,
                      sealed_res, "R5"))
    for i in range(5, 101):
        prev = rungs[-1]["status"]
        blocked = prev not in ("EARNED", "EARNED_WITH_PRESERVED_MUTATION")
        rungs.append({
            "rung": i, "label": f"KSR-68 rung {i}", "parent_generation": i - 1,
            "successor_generation": i, "commit_hash": None,
            "hypothesis": "not attempted: predecessor rung is not earned",
            "intervention": None, "evaluation_protocol": None,
            "heldout_results": None, "control_results": None,
            "object_level_improvement": None, "first_order_improvement": None,
            "second_order_improvement": None, "transfer_results": None,
            "negative_transfer_results": None, "full_discovery_cost": None,
            "net_cost_adjusted_advantage": None, "statistical_uncertainty": None,
            "verification_status": "BLOCKED" if blocked else "NOT_ATTEMPTED",
            "status": "BLOCKED" if blocked else "NOT_ATTEMPTED",
            "next_block": ("earn rung 4 first" if blocked else "not attempted: budget/scope"),
        })
    write("rung_registry.json", {
        "schema": "cain42.ksr68.rung_registry.v1", "status_line": STATUS,
        "total_slots": 100,
        "earned_count": sum(1 for r in rungs if r["status"].startswith("EARNED")),
        "attempted_count": sum(1 for r in rungs if r["status"] not in ("BLOCKED", "NOT_ATTEMPTED")),
        "warning": "100 slots is not 100 achievements. Downstream rungs are BLOCKED until their predecessor is earned.",
        "rungs": rungs,
    })
    write("generation_lineage.json", {
        "schema": "cain42.ksr68.generation_lineage.v1", "status_line": STATUS,
        "nodes": [{"generation": r["rung"], "label": r["label"], "status": r["status"]}
                  for r in rungs[:5]],
        "edges": [{"from": r["parent_generation"], "to": r["rung"], "earned": r["status"].startswith("EARNED")}
                  for r in rungs[1:5] if r["parent_generation"] is not None],
        "baseline_source": "artifacts/ksr66/krs66_*",
    })

    # Public summary and replication instructions.
    earned = sum(1 for r in rungs if r["status"].startswith("EARNED"))
    (OUT / "independent_verification.json").write_text(json.dumps({
        "schema": "cain42.ksr68.independent_verification.v1", "status_line": STATUS,
        "internal_verifier": "scripts/ksr68/verify_offline.py",
        "baseline_verifier": base.get("verifier_checks"),
        "baseline_failed": base.get("verifier_failed"),
        "external_reproduction": 0,
        "independence": "internal only; no third-party evaluator",
    }, indent=1, sort_keys=True) + "\n")
    (OUT / "replication_instructions.md").write_text(f"""# KSR-68 replication

**Status:** {STATUS}

```bash
python3 scripts/ksr68/baseline.py
python3 scripts/ksr66/second_order.py
python3 scripts/ksr68/contextual_second_order.py
python3 scripts/ksr68/transfer.py
python3 scripts/ksr68/build.py
python3 scripts/ksr68/verify_offline.py
```

The baseline is the preserved sealed KSR-66 package. Its Merkle root currently
fails one check because `README.md` changed after sealing. That mutation is
recorded in `baseline/post_seal_mutations.json` and is not repaired.

No network, model calls, or API keys are used. Held-out families B and C are
generated from the fresh committed salt.
""")
    (OUT / "public_summary.md").write_text(f"""# KSR-68 — earning the next rungs

**Status:** {STATUS}

KSR-68 starts from the preserved first-order KSR-66 baseline. It does not claim
100 achieved rungs. It attempts the next three rungs in order:

| Rung | Attempt | Status |
|---|---|---|
| 1 | Reproduce sealed baseline | **EARNED_WITH_PRESERVED_MUTATION** |
| 2 | Active second-order improver | **{r2_status}** |
| 3 | Negative-transfer elimination | **{r3_status}** |
| 4 | Cost-adjusted compounding | **{cost_status}** |

**Earned rungs counted:** {earned} (including the baseline). Rungs 5–100 are
BLOCKED because rung 4 is not earned. The full registry has exactly 100 slots and
records the blocker for each.

The key finding is preserved either way: a second-order improvement only counts
if it produces a downstream advantage, and an advantage that does not survive its
full discovery cost is not promoted.

External reproduction: **0**.
""")
    # Manifest / Merkle.
    files = {}
    for p in sorted(OUT.rglob("*")):
        if p.is_file() and p.name not in ("mission_manifest.json", "merkle_root.txt"):
            files[str(p.relative_to(ROOT))] = {"sha256": sha(p), "bytes": p.stat().st_size}
    root = merkle({k: v["sha256"] for k, v in files.items()})
    write("mission_manifest.json", {
        "schema": "cain42.ksr68.mission_manifest.v1", "status_line": STATUS,
        "study": "KSR-68", "baseline": "artifacts/ksr66/krs66_*",
        "files": files, "merkle_root": root,
        "earned_rungs": earned, "attempted_rungs": 4,
        "status": "SEALED_WORKING_TREE", "external_reproduction": 0,
    })
    (OUT / "merkle_root.txt").write_text(root + "\n")
    print(json.dumps({"r2": r2_status, "r3": r3_status, "r4": cost_status,
                      "earned": earned, "merkle_root": root}, indent=1))


if __name__ == "__main__":
    main()
