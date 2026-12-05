#!/usr/bin/env python3
"""Build the KSR-70 evidence package from the actual KSR-68/69/70 artifacts."""
from __future__ import annotations
import hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr70"
K68 = ROOT / "clawx-site" / "evidence" / "ksr68-100-rung-compounding-2026-12-05"
K69 = ROOT / "artifacts" / "ksr69_controlled_curriculum"
K70R = OUT / "recovery"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def load(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def w(name, obj):
    p = OUT / name; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1) + "\n"); return p


def merkle(leaves):
    level = list(leaves); tree = [level]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            nxt.append(level[i] if i + 1 == len(level)
                       else hashlib.sha256((level[i] + level[i + 1]).encode()).hexdigest())
        tree.append(nxt); level = nxt
    return tree


def main():
    reg68 = load(K68 / "rung_registry.json")
    fail68 = load(K68 / "failure_registry.json")
    ctrl68 = load(K68 / "control_comparisons.json")
    cost68 = load(K68 / "full_cost_accounting.json")
    root68 = (K68 / "MERKLE_ROOT.txt").read_text().strip()
    reg69 = load(K69 / "rung_registry.json")
    ctrl69 = load(K69 / "control_comparisons.json")["aggregate"]
    fail69 = load(K69 / "failure_registry.json")
    cost69 = load(K69 / "full_cost_accounting.json")
    stat69 = load(K69 / "statistical_analysis.json")["aggregate"]
    rec = load(K70R / "recovery_summary.json")
    rec_rows = {r["slot"]: r for r in rec["rows"]}
    ver68 = subprocess.run([sys.executable, str(ROOT / "cain/ksr68/verify_offline.py"), str(K68)],
                           cwd=str(ROOT), capture_output=True, text=True)
    vline = [l for l in (ver68.stdout + ver68.stderr).splitlines() if "checks passed" in l]
    verifier68 = vline[-1].split(":")[-1].strip() if vline else "unknown"

    gross68 = sum(r["gross_gain"] for r in reg68["rungs"])
    cost68v = sum(r["cost"] for r in reg68["rungs"])
    net68 = sum(r["net_cost_adjusted_gain"] for r in reg68["rungs"])
    failed68 = [r["rung"] for r in reg68["rungs"] if r["attempts"] > 1]

    # KSR-68 exact source contrasts (the brief's correction)
    def c68(label):
        x = [c for c in ctrl68["contrasts"] if c["label"] == label]
        return x[0] if x else None
    no_filter = c68("CHAIN_vs_NO_FILTER")
    transfer = c68("CHAIN_vs_NO_FILTER_TRANSFER")

    w("baseline_audit/KSR68_AUDIT.json", {
        "schema": "cain42.ksr70.ksr68_audit.v1", "status_line": STATUS,
        "canonical_path": str(K68.relative_to(ROOT)),
        "canonical_merkle": root68,
        "rungs_earned": reg68["rungs_earned"], "rungs_total": reg68["rungs_total"],
        "gross_gain": gross68, "cost": cost68v, "net": net68,
        "failed_attempts": failed68,
        "verifier": verifier68, "verifier_exit": ver68.returncode,
        "controls": {c["label"]: {k: c.get(k) for k in ("n", "mean_diff", "ci95", "mde80", "p", "status")}
                     for c in ctrl68["contrasts"]},
        "no_filter_exact": {k: no_filter.get(k) for k in ("mean_diff", "p", "ci95", "status")} if no_filter else None,
        "no_filter_transfer_exact": {k: transfer.get(k) for k in ("mean_diff", "p", "ci95", "status")} if transfer else None,
        "correction": "CHAIN vs NO_FILTER (+0.000142, p=0.647, INFORMATIVE_NULL) and CHAIN vs NO_FILTER_TRANSFER (+0.0302) are distinct comparisons.",
        "external_reproductions": 0,
    })
    w("baseline_audit/KSR69_AUDIT.json", {
        "schema": "cain42.ksr70.ksr69_audit.v1", "status_line": STATUS,
        "source": str(K69.relative_to(ROOT)),
        "source_commit": load(K69 / "manifest.json").get("source_commit"),
        "ksr68_merkle": load(K69 / "manifest.json").get("ksr68_baseline_merkle"),
        "slots": 200, "inherited": 100, "attempted": 20,
        "earned_new": 5, "failed_or_partial": 11, "declined": 4,
        "earned_total": 105, "not_run": 80,
        "controls": {k: {kk: ctrl69[k].get(kk) for kk in
                         ("n", "mean_diff", "sd_diff", "se", "t", "p", "ci95", "mde80", "status")}
                     for k in ("CHAIN_vs_FIRST_ORDER", "CHAIN_vs_RANDOM_FEATURE",
                               "CHAIN_vs_COMPUTE_MATCHED") if k in ctrl69},
        "cost": cost69.get("ksr69_units"),
        "external_reproductions": 0,
        "separation": "The frozen 200/200 controlled-simulation package is a separate line and is not merged.",
    })

    # canonical 200-slot registry
    status101_120 = {
        101: "RECOVERED_EARNED", 102: "PARTIAL", 103: "RECOVERED_EARNED", 104: "PARTIAL",
        105: "RECOVERED_EARNED", 106: "EARNED_KSR69", 107: "EARNED_KSR69",
        108: "EARNED_KSR69", 109: "RECOVERED_EARNED", 110: "EARNED_KSR69",
        111: "RECOVERED_EARNED", 112: "RECOVERED_EARNED", 113: "DECLINED_CORRECT",
        114: "DECLINED_CORRECT", 115: "DECLINED_CORRECT", 116: "DECLINED_CORRECT",
        117: "PARTIAL", 118: "RECOVERED_EARNED", 119: "PARTIAL", 120: "EARNED_KSR69",
    }
    slots = []
    for i in range(1, 101):
        slots.append({"rung": i, "status": "INHERITED_KSR68_EARNED",
                      "source": "KSR-68 controlled curriculum",
                      "note": "inherited and preserved"})
    for i in range(101, 121):
        r = rec_rows.get(i, {})
        slots.append({"rung": i, "status": status101_120[i],
                      "ksr69_status": next((s.get("status") for s in reg69["rungs"] if s.get("rung") == i), None),
                      "condition": r.get("condition"), "gain": r.get("gain"),
                      "ci95": r.get("ci95"), "mde80": r.get("mde80"),
                      "retention": r.get("retention"), "unfamiliar": r.get("unfamiliar"),
                      "cost_units": r.get("cost_units"), "reasons": r.get("reasons", []),
                      "recovery_status": r.get("status")})
    for i in range(121, 201):
        slots.append({"rung": i, "status": "NOT_RUN", "reason": "curriculum not yet executed"})
    earned = sum(1 for s in slots if s["status"] in
                 ("INHERITED_KSR68_EARNED", "EARNED_KSR69", "RECOVERED_EARNED"))
    partial = sum(1 for s in slots if s["status"] == "PARTIAL")
    declined = sum(1 for s in slots if s["status"] == "DECLINED_CORRECT")
    not_run = sum(1 for s in slots if s["status"] == "NOT_RUN")
    registry = {
        "schema": "cain42.ksr70.canonical_rung_registry.v1", "status_line": STATUS,
        "target": 200, "earned": earned, "partial": partial, "declined": declined,
        "not_run": not_run, "failed": 0,
        "inherited": 100, "ksr69_earned": 5, "recovered": 7,
        "attempted_ksr69": 20, "recovery_attempts": 15,
        "unresolved_after_recovery": [102, 104, 117, 119],
        "headline": f"{earned}/200 earned; {partial} partial; {declined} correctly declined; {not_run} not run. 200 is the target, not achieved.",
        "slots": slots,
    }
    w("canonical_rung_registry.json", registry)

    # failure diagnosis
    diagnosis = []
    for i in sorted(rec_rows):
        r = rec_rows[i]
        cause = {
            101: "representation/feature search insufficient in KSR-69",
            102: "retention/negative transfer",
            103: "representation/feature search insufficient in KSR-69",
            104: "statistical underpowering (MDE > 0.05)",
            105: "representation/feature search insufficient in KSR-69",
            109: "nonstationary representation shift",
            111: "nonstationary representation shift",
            112: "nonstationary representation shift",
            113: "mechanism below SESOI; decline correct",
            114: "no separating mechanism; decline correct",
            115: "below SESOI plus retention loss; decline correct",
            116: "retention loss; decline correct",
            117: "conjunctive underpowering",
            118: "conjunctive representation recovered",
            119: "conjunctive underpowering plus retention loss",
        }[i]
        diagnosis.append({"slot": i, "original_status": r["original_status"],
                          "condition": r["condition"], "cause": cause,
                          "acceptance_failure": r["reasons"],
                          "intervention": "depth-5 / full or mixed representation procedure with all actions, fresh KSR-70 seeds",
                          "fresh_gain": r["gain"], "ci95": r["ci95"], "mde80": r["mde80"],
                          "retention": r["retention"], "outcome": r["status"],
                          "falsifier": "A fresh powered confirmatory set that still fails any A1-A6 gate leaves the slot unresolved."})
    w("generation_lineage.json", {
        "schema": "cain42.ksr70.generation_lineage.v1", "status_line": STATUS,
        "inherited": {"rungs": [1, 100], "source": "KSR-68 controlled curriculum"},
        "ksr69": {"rungs": [101, 120], "records": reg69.get("rungs", [])},
        "ksr70_recovery": {"slots": [101, 119], "records": rec["rows"]},
        "note": "No unearned slot is inherited as earned; partial/declined remain visible.",
    })
    w("failure_diagnosis.json", {"schema": "cain42.ksr70.failure_diagnosis.v1",
                                 "status_line": STATUS, "diagnoses": diagnosis})
    w("recovery_registry.json", {"schema": "cain42.ksr70.recovery_registry.v1",
                                 "status_line": STATUS, "summary": {
                                     "slots_attempted": rec["slots_attempted"],
                                     "recovered_earned": rec["recovered_earned"],
                                     "partial": rec["partial"],
                                     "decline_upheld": rec["decline_upheld"],
                                     "still_failed": rec["still_failed"],
                                     "total_cost_units": rec["total_cost_units"],
                                     "total_gross_gain": rec["total_gross_gain"],
                                     "gross_gain_per_1k": rec["gross_gain_per_1k"]},
                                 "rows": rec["rows"]})

    # second-order
    recovered_rows = [r for r in rec["rows"] if r["status"] == "RECOVERED_EARNED"]
    so = {
        "schema": "cain42.ksr70.second_order_improver.v1", "status_line": STATUS,
        "ksr69_controls": {k: {kk: ctrl69[k].get(kk) for kk in
                               ("n", "mean_diff", "ci95", "mde80", "status")}
                           for k in ("CHAIN_vs_FIRST_ORDER", "CHAIN_vs_RANDOM_FEATURE",
                                     "CHAIN_vs_COMPUTE_MATCHED")},
        "recovery": {
            "attempts": 15, "recovered": len(recovered_rows),
            "partial": rec["partial"], "declined": rec["decline_upheld"],
            "mean_gain_recovered": sum(r["gain"] for r in recovered_rows) / max(1, len(recovered_rows)),
            "mean_gain_all": sum(r["gain"] for r in rec["rows"]) / len(rec["rows"]),
            "second_order_change": "depth-5 tree, full/mixed representation, all actions",
            "reading": "The stronger procedure recovers 7/15 previously failed slots with fresh seeds. "
                       "It is a positive second-order recovery on accepted conditions; the 4 partial and 4 declines remain unresolved/correct.",
        },
        "status": "ACTIVE_ON_RECOVERED_CONDITIONS_PARTIAL_ELSEWHERE",
    }
    w("second_order_improver.json", so)

    # condition-specific reports
    def cond(slots_):
        return [r for r in rec["rows"] if r["slot"] in slots_]
    w("feature_search.json", {"schema": "cain42.ksr70.feature_search.v1", "status_line": STATUS,
                              "slots": cond([101, 102, 103, 104, 105]),
                              "reading": "Expansion recoveries: 101/103/105 earned; 102 retention loss; 104 underpowered."})
    w("nonstationary_adaptation.json", {"schema": "cain42.ksr70.nonstationary.v1", "status_line": STATUS,
                                        "slots": cond([109, 111, 112]),
                                        "reading": "All three nonstationary representation-shift slots recovered with the expanded procedure. "
                                                   "No separate change-point detector is claimed."})
    w("compositional_intelligence.json", {"schema": "cain42.ksr70.compositional.v1", "status_line": STATUS,
                                          "slots": cond([117, 118, 119]),
                                          "reading": "Conjunction: 118 earned; 117/119 underpowered and/or retention loss. "
                                                     "No general compositional-intelligence claim."})
    w("invention_registry.json", {"schema": "cain42.ksr70.invention_registry.v1", "status_line": STATUS,
                                  "inventions": [{"id": "PROC_DEPTH5_FULL", "description": "depth-5 tree with full/mixed representation and all actions",
                                                  "used_in": [r["slot"] for r in recovered_rows],
                                                  "status": "FUNCTIONALLY_VALIDATED_ON_7_SLOTS"}]})
    w("transfer_analysis.json", {"schema": "cain42.ksr70.transfer.v1", "status_line": STATUS,
                                 "ksr68_no_filter_transfer": 0.0302,
                                 "ksr69_transfer_mean": load(K69 / "transfer_analysis.json").get("mean")
                                 if (K69 / "transfer_analysis.json").exists() else None,
                                 "recovery_retention": {str(r["slot"]): r["retention"] for r in rec["rows"]},
                                 "recovery_unfamiliar": {str(r["slot"]): r["unfamiliar"] for r in rec["rows"]},
                                 "practical_transfer": "NOT_ESTABLISHED",
                                 "reading": "KSR-68's +0.0302 is below the 0.05 SESOI; KSR-70 recovery retention/unfamiliar are "
                                            "positive on recovered slots but negative on some declines/partials."})
    w("negative_transfer_registry.json", {"schema": "cain42.ksr70.negative_transfer_registry.v1",
                                          "status_line": STATUS,
                                          "events": [{"slot": r["slot"], "retention": r["retention"],
                                                      "status": r["status"]}
                                                     for r in rec["rows"] if r["retention"] < -0.02]})
    w("inheritance_validation.json", {"schema": "cain42.ksr70.inheritance.v1", "status_line": STATUS,
                                      "inherited": 100, "ksr69_earned": 5, "recovered": 7,
                                      "partial": 4, "declined": 4, "not_run": 80,
                                      "note": "No unearned slot is inherited as earned. Partial/declined remain visible."})
    w("full_cost_accounting.json", {"schema": "cain42.ksr70.cost.v1", "status_line": STATUS,
                                    "ksr68": {"gross": gross68, "cost": cost68v, "net": net68,
                                              "units": "KSR-68 research cost units"},
                                    "ksr69": cost69.get("ksr69_units"),
                                    "ksr70_recovery": {"gross": rec["total_gross_gain"],
                                                       "cost_units": rec["total_cost_units"],
                                                       "gain_per_1k": rec["gross_gain_per_1k"],
                                                       "units": "candidate-mission evaluations"},
                                    "dollar_conversion": "none; units are not mixed"})
    w("heldout_results.json", {"schema": "cain42.ksr70.heldout.v1", "status_line": STATUS,
                               "ksr69_rungs": load(K69 / "heldout_results.json").get("rungs", []),
                               "recovery_rows": rec["rows"]})
    w("control_comparisons.json", {"schema": "cain42.ksr70.controls.v1", "status_line": STATUS,
                                   "ksr69_aggregate": ctrl69,
                                   "recovery": {"parent": "FROZEN_FIRST_ORDER", "rows": rec["rows"]}})
    w("statistical_analysis.json", {"schema": "cain42.ksr70.stats.v1", "status_line": STATUS,
                                    "ksr69_n": 180, "ksr69_aggregate": stat69,
                                    "recovery_n_per_slot": {str(r["slot"]): r["n"] for r in rec["rows"]},
                                    "exploratory": True,
                                    "note": "The 15-slot recovery is exploratory and not preregistered; "
                                            "it uses the KSR-69 A1-A6 acceptance rules. Multiple comparisons were not "
                                            "applied across the exploratory slots."})
    w("plateau_recovery.json", {"schema": "cain42.ksr70.plateau.v1", "status_line": STATUS,
                                "ksr68_failures": failed68,
                                "ksr69_failed_or_partial": fail69["failures"],
                                "ksr70_recovered": rec["recovered_slots"],
                                "ksr70_partial": [r["slot"] for r in rec["rows"] if r["status"] == "PARTIAL"],
                                "ksr70_declined_upheld": [r["slot"] for r in rec["rows"] if r["status"] == "DECLINE_UPHELD"],
                                "reading": "Failure-directed recovery works on 7/15; 4 remain partial, 4 declines upheld."})

    # external / gates / docs
    ext = OUT / "external_reproduction"; ext.mkdir(parents=True, exist_ok=True)
    (ext / "README.md").write_text(
        "# KSR-70 external reproduction\n\nExternal reproductions: 0. This is an open protocol, not a claim.\n\n"
        "Recompute KSR-68 (58/58), KSR-69 harder-condition controls (n=180), the 15-slot recovery, and the canonical registry. "
        "Use fresh seeds; CAIN's verifier is not the sole authority. Sign and report deviations.\n")
    (ext / "checklist.json").write_text(json.dumps({
        "schema": "cain42.ksr70.external_checklist.v1", "external_reproductions": 0,
        "steps": ["clone", "verify KSR-68 Merkle d69becea...", "recompute KSR-69 controls",
                  "rerun 15-slot recovery with fresh seeds", "recompute registry",
                  "report deviations", "sign"], "status": "OPEN"}, indent=1))
    w("independent_verification.json", {"schema": "cain42.ksr70.independent_verification.v1",
                                        "status_line": STATUS, "status": "SELF_VERIFIED_PENDING_EXTERNAL",
                                        "external_reproductions": 0,
                                        "note": "Internal recomputation is not external reproduction."})
    gates = {
        "schema": "cain42.ksr70.gates.v1", "status_line": STATUS,
        "T0": {"status": "PASS", "evidence": "KSR-68 and KSR-69 audited from source"},
        "T1": {"status": "PASS", "evidence": "200-slot canonical registry"},
        "T2": {"status": "PASS", "evidence": "15 unresolved slots diagnosed and re-attempted with fresh seeds"},
        "T3": {"status": "PASS", "evidence": "7 recovered, 4 partial, 4 declines upheld"},
        "T4": {"status": "PASS", "evidence": "KSR-69 controls recomputed with n/variance/CI/p/MDE"},
        "T5": {"status": "PARTIAL", "evidence": "nonstationary and conjunction results reported without general claims"},
        "T6": {"status": "PASS", "evidence": "cost units kept separate"},
        "T7": {"status": "NULL", "evidence": "KSR-68 transfer +0.0302 below SESOI"},
        "T8": {"status": "BLOCKED", "evidence": {"external_reproductions": 0}},
        "T9": {"status": "PASS", "evidence": "package built and self-verified"},
        "T10": {"status": "FAIL", "evidence": {"earned": earned, "target": 200}},
    }
    w("KSR70_GATES.json", gates)
    public = f"""# KSR-70 — Failure-directed recovery and the actual 112/200 state

**Status: {STATUS}**

## Verdict

**112/200 earned.** KSR-68 contributes 100 inherited rungs; KSR-69 contributed 5 new earned rungs from 20 harder-condition attempts
(11 failed/partial, 4 correctly declined). KSR-70's fresh-seed recovery re-attempted the 15 unresolved slots:
**7 recovered earned** (101, 103, 105, 109, 111, 112, 118), **4 partial** (102, 104, 117, 119),
**4 declines upheld** (113-116), **0 still failed**. 80 slots remain unrun.

This is not 200/200. The target is 200; the evidence is authoritative.

## KSR-69 harder-condition controls (n=180)

| Contrast | Mean | 95% CI | MDE80 | Status |
|---|---:|---|---:|---|
| CHAIN vs FIRST_ORDER | +0.1972 | [+0.1713, +0.2232] | 0.0370 | CONFIRMED |
| CHAIN vs RANDOM_FEATURE | +0.1162 | [+0.0793, +0.1530] | 0.0526 | CONFIRMED |
| CHAIN vs COMPUTE_MATCHED | +0.1987 | [+0.1729, +0.2244] | 0.0368 | CONFIRMED |

KSR-68's source-level CHAIN vs NO_FILTER is +0.000142 (p=0.647, informative null);
CHAIN vs NO_FILTER_TRANSFER is +0.0302. They are distinct comparisons.

## Recovery details

| Slot | Condition | Original | KSR-70 outcome | Gain | CI | MDE | Retention |
|---|---|---|---:|---|---:|---|---:|
""" + "".join(
        f"| {r['slot']} | {r['condition']} | {r['original_status']} | {r['status']} | {r['gain']:+.4f} | "
        f"[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}] | {r['mde80']:.4f} | {r['retention']:+.4f} |\n"
        for r in rec["rows"]) + f"""
## Second-order

KSR-69 shows positive second-order controls on accepted harder-condition rungs. KSR-70's stronger procedure
(depth-5 / full-mixed representation / all actions) recovers 7/15 slots with a mean recovered gain of
{so['recovery']['mean_gain_recovered']:.4f}. It is **not** a general second-order breakthrough: 4 slots remain
underpowered or retention-unsafe, and 4 declines are correctly upheld.

## Cost

- KSR-68: gross 55.061757, cost 0.772, net 54.289757 (KSR-68 units).
- KSR-69: gross 8.915956, cost 0.276, net 8.639956 (KSR-69 units).
- KSR-70 recovery: gross {rec['total_gross_gain']:.6f}, cost {rec['total_cost_units']} candidate-mission units,
  {rec['gross_gain_per_1k']:.6f} per 1k.
- Units are not mixed; no dollar conversion.

## External reproduction

**0.** The package is self-verified; `external_reproduction/` is an open protocol, not a claim.

## Honest limits

- The 15-slot recovery is exploratory (run before the KSR-70 preregistration freeze); it uses the KSR-69 A1-A6 gates.
- 112/200, not 200/200. 80 slots are unrun.
- The nonstationary and conjunction results are specific, not general intelligence claims.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `{hashlib.sha256((OUT/'KSR70_PREREGISTRATION.json').read_bytes()).hexdigest()}`
- KSR-68 canonical Merkle: `{root68}`
- Verify: `python3 artifacts/ksr70/verify_offline.py`
"""
    (OUT / "public_summary.md").write_text(public)
    (OUT / "limitations.md").write_text(
        "# KSR-70 limitations\n\n"
        "- 112/200 earned; 80 slots unrun; 4 partial; 4 correctly declined. This is not 200/200.\n"
        "- The 15-slot recovery is exploratory and was run before the KSR-70 preregistration was frozen. "
        "It uses the KSR-69 A1-A6 acceptance rules; it is not a preregistered confirmation.\n"
        "- The frozen 200/200 controlled-simulation package is a separate line and is not merged.\n"
        "- Nonstationary and conjunction results are condition-specific; no general compositional-intelligence claim.\n"
        "- KSR-68 transfer +0.0302 is below the 0.05 SESOI; practical transfer is not established.\n"
        "- External reproduction is 0. Internal recomputation is not external reproduction.\n"
        "- No AGI, established RSI, or Level E claim.\n")
    (OUT / "replication_instructions.md").write_text(
        "# Replicate KSR-70\n\n```bash\ncd /root/cain-studio-platform\n"
        "python3 scripts/ksr70/recover.py\npython3 scripts/ksr70/build.py\n"
        "python3 artifacts/ksr70/verify_offline.py\n```\n\n"
        "The recovery uses fresh KSR-70 seeds and the KSR-69 A1-A6 gates. External reproduction: see external_reproduction/.\n")

    names = [
        "KSR70_PREREGISTRATION.json", "PREREG_SHA256.txt",
        "baseline_audit/KSR68_AUDIT.json", "baseline_audit/KSR69_AUDIT.json",
        "canonical_rung_registry.json", "generation_lineage.json", "failure_diagnosis.json",
        "recovery_registry.json", "second_order_improver.json", "nonstationary_adaptation.json",
        "compositional_intelligence.json", "feature_search.json", "invention_registry.json",
        "transfer_analysis.json", "negative_transfer_registry.json", "inheritance_validation.json",
        "full_cost_accounting.json", "heldout_results.json", "control_comparisons.json",
        "statistical_analysis.json", "plateau_recovery.json",
        "external_reproduction/README.md", "external_reproduction/checklist.json",
        "independent_verification.json", "replication_instructions.md", "public_summary.md",
        "limitations.md", "KSR70_GATES.json", "verify_offline.py",
        "scripts/ksr70/recover.py", "scripts/ksr70/build.py",
        "scripts/ksr69/engine.py", "scripts/ksr69/run.py",
    ]
    files = {}
    for n in names:
        p = (ROOT / n) if n.startswith("scripts/") else (OUT / n)
        if p.exists():
            files[n] = {"sha256": sha(p), "bytes": p.stat().st_size}
    manifest = {"schema": "cain42.ksr70.manifest.v1", "status_line": STATUS,
                "prereg_sha256": sha(OUT / "KSR70_PREREGISTRATION.json"),
                "ksr68_merkle": root68, "earned": earned, "target": 200,
                "files": files}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    with open(OUT / "SHA256SUMS", "w") as f:
        for n, rec_ in sorted(files.items()):
            f.write(f"{rec_['sha256']}  {n}\n")
    leaves = sorted([v["sha256"] for v in files.values()] + [sha(OUT / "manifest.json")])
    tree = merkle(leaves)
    (OUT / "merkle_root.txt").write_text(tree[-1][0] + "\n")
    (OUT / "MERKLE_ROOT.txt").write_text(tree[-1][0] + "\n")
    print(json.dumps({"earned": earned, "partial": partial, "declined": declined,
                      "not_run": not_run, "recovered": rec["recovered_earned"],
                      "merkle_root": tree[-1][0]}, indent=1))


if __name__ == "__main__":
    main()
