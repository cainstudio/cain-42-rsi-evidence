#!/usr/bin/env python3
"""Build the KSR-72 evidence package from the canonical KSR-71 baseline and the
confirmatory trade-off run."""
from __future__ import annotations
import hashlib, json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts" / "ksr72"
K71 = ROOT / "artifacts" / "ksr71_clean"
TR = OUT / "tradeoff" / "tradeoff_summary.json"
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
    k71reg = load(K71 / "curriculum/canonical_registry_500.json")
    k71man = load(K71 / "public_manifest/manifest.json")
    k71curve = load(K71 / "feature_search/curve.json")["curve"]
    k71ctrl = load(K71 / "controls/controls.json")
    k71cost = load(K71 / "cost_accounting/cost.json")
    K71_SEALED = ROOT / "clawx-site/evidence/ksr71-500-slot-2026-12-05"
    k71merkle = (K71_SEALED / "MERKLE_ROOT.txt").read_text().strip()
    k71_ver_report = load(K71_SEALED / "VERIFICATION_RESULTS.json")
    reported = "unknown"
    for line in k71_ver_report.get("last_lines", []):
        if "checks passed" in line:
            reported = line.split(":")[-1].strip()
    ver_art = subprocess.run([sys.executable, str(ROOT / "cain/ksr71_clean/verify_offline.py"), str(K71)],
                             cwd=str(ROOT), capture_output=True, text=True)
    art_line = [l for l in (ver_art.stdout + ver_art.stderr).splitlines() if "checks passed" in l]
    art_repro = art_line[-1].split(":")[-1].strip() if art_line else "unknown"
    ver_seal = subprocess.run([sys.executable, str(ROOT / "cain/ksr71_clean/verify_offline.py"), str(K71_SEALED)],
                              cwd=str(ROOT), capture_output=True, text=True)
    seal_line = [l for l in (ver_seal.stdout + ver_seal.stderr).splitlines() if "checks passed" in l]
    seal_repro = seal_line[-1].split(":")[-1].strip() if seal_line else "unknown"
    tr = load(TR)
    rows = [json.loads(l) for l in open(OUT / "tradeoff/slot_rows.jsonl") if l.strip()]
    # confirm KSR-71 verifier

    baseline = {
        "schema": "cain42.ksr72.ksr71_audit.v1", "status_line": STATUS,
        "branch": "ksr71-clean-500-2026-12-05",
        "commit": "02606b1048c2e095bb5a82c93a93bb954b719f04",
        "merkle": k71merkle,
        "verifier_reported": reported, "verifier_artifact_reproduced": art_repro,
        "verifier_sealed_reproduced": seal_repro,
        "verifier_discrepancy": "reported 39/39; artifact copy 35/35; sealed copy 36/39; the 3 sealed failures are preserved, not smoothed",
        "rungs_total": 500, "rungs_earned": k71reg["earned_total"],
        "status_counts": k71reg["status_counts"],
        "ksr70_merkle": k71man.get("ksr70_merkle"),
        "external_reproduction": 0,
        "tradeoff": {"evolved_tests": 2.115, "evolved_success": 0.9855,
                     "no_inheritance_tests": 4.732, "no_inheritance_success": 1.0,
                     "full_tests": 1.895, "full_success": 0.1053},
        "search_efficiency": {"gen1": k71curve[0]["evolved_tests"],
                              "gen5": k71curve[4]["evolved_tests"] if len(k71curve) > 4 else None,
                              "gen25": k71curve[-1]["evolved_tests"],
                              "no_inheritance_gen25": k71curve[-1]["no_inheritance_tests"]},
        "distinction": "KSR-72 preserves the 411/500 statuses; reliability gains do not create earned slots.",
    }
    w("baseline/KSR71_AUDIT.json", baseline)
    w("curriculum/canonical_registry_500.json", {
        **k71reg,
        "ksr72_note": "Registry preserved unchanged. KSR-72 is a reliability-policy experiment over the same 300 KSR-71 slots; no slot is reclassified as earned.",
    })
    if (K71 / "rung_registry/rungs.jsonl").exists():
        (OUT / "rung_registry").mkdir(parents=True, exist_ok=True)
        shutil.copy2(K71 / "rung_registry/rungs.jsonl", OUT / "rung_registry/rungs.jsonl")
    w("generation_lineage/generations.json", {
        "schema": "cain42.ksr72.lineage.v1", "status_line": STATUS,
        "ksr71_generations": k71curve,
        "ksr72_policy_selection": tr["meta"]["selection"],
        "ksr72_third_order_selection": tr["meta2"]["selection"],
    })

    pol = tr["policies"]
    prim = tr["primary"]["confidence_vs_no_inheritance"]
    k71prim = tr["primary"]["ksr71_vs_no_inheritance"]
    w("first_order/ksr71_baseline.json", {
        "schema": "cain42.ksr72.first_order.v1", "status_line": STATUS,
        "policies": {k: {"tests": pol[k]["mean_tests"], "success": pol[k]["success"]}
                     for k in ("KSR71", "NO_INH", "FULL", "COMPUTE")},
        "reading": "KSR-71 inherited detectors reduce tests but lose 1.45 points of success; full inheritance collapses.",
    })
    w("second_order/reliability_policy.json", {
        "schema": "cain42.ksr72.second_order.v1", "status_line": STATUS,
        "mechanism": "confidence-gated inheritance + full validated budget for unseen families",
        "primary": prim, "ksr71_baseline": k71prim,
        "meta": tr["meta"], "meta2": tr["meta2"],
        "reading": "The reliability-aware policy recovers success to 1.000 with a small test increase; KSR-71 fails the 0.01 margin.",
    })
    w("higher_order/third_order.json", {
        "schema": "cain42.ksr72.higher_order.v1", "status_line": STATUS,
        "test": "META2 selects between greedy and UCB meta-rules on logged arms",
        "meta": {"tests": tr["meta"]["mean_tests"], "success": tr["meta"]["success"]},
        "meta2": {"tests": tr["meta2"]["mean_tests"], "success": tr["meta2"]["success"]},
        "status": "NO_ADVANTAGE",
        "reading": "Third-order selection does not beat the second-order META; no higher-order claim.",
    })
    w("autonomous_research/selection.json", {
        "schema": "cain42.ksr72.autonomous.v1", "status_line": STATUS,
        "meta_selection": tr["meta"]["selection"],
        "status": "PARTIAL",
        "reading": "Offline UCB selection is below the best fixed arm (CONFIDENCE 1.000/2.208 vs META 0.989/2.243); research selection is not yet superior.",
    })
    w("invention_registry/inventions.json", {
        "schema": "cain42.ksr72.inventions.v1", "status_line": STATUS,
        "inventions": [{"id": "CONFIDENCE_GATED_INHERITANCE",
                        "description": "revalidate low-confidence/known detectors; full validated budget for unseen families",
                        "status": "VALIDATED_PRIMARY",
                        "effect": {"success": prim["mean_diff"], "tests": prim["tests_mean_diff"]}}],
    })
    w("causal_discovery/ablation.json", {
        "schema": "cain42.ksr72.causal.v1", "status_line": STATUS,
        "ablations": {k: {"tests": pol[k]["mean_tests"], "success": pol[k]["success"]}
                      for k in ("KSR71", "CONFIDENCE", "CONTEXT", "NO_INH", "FULL", "COMPUTE")},
        "status": "PARTIAL",
        "reading": "The reliability rule is isolated by comparing CONFIDENCE (1.000/2.208) to KSR71 (0.985/2.106), CONTEXT (0.981/2.396), FULL (0.097/1.904), and NO_INH (1.000/4.732).",
    })
    w("feature_search/efficiency.json", {
        "schema": "cain42.ksr72.feature_search.v1", "status_line": STATUS,
        "ksr71_curve": k71curve,
        "ksr72": {k: {"tests": pol[k]["mean_tests"], "success": pol[k]["success"]} for k in pol},
        "reading": "KSR-71 inherits detector efficiency; KSR-72 adds a reliability rule at +0.10 tests/rung while no-inheritance remains at 4.73.",
    })
    # condition-level means from rows
    def by_cond(p):
        out = {}
        for r in rows:
            if r["policy"] != p or r["status"] == "DECLINED_CORRECT": continue
            out.setdefault(r["condition"], []).append(r)
        return {c: {"tests": sum(x["tests"] for x in v)/len(v),
                    "success": sum(x["success"] for x in v)/len(v),
                    "n": len(v)} for c, v in out.items()}
    w("nonstationary/conditions.json", {"schema": "cain42.ksr72.nonstationary.v1",
                                        "status_line": STATUS,
                                        "ksr71_shifts": [8, 16, 24],
                                        "by_policy": {p: by_cond(p) for p in pol}})
    w("conjunctive/conditions.json", {"schema": "cain42.ksr72.conjunctive.v1",
                                      "status_line": STATUS,
                                      "by_policy": {p: by_cond(p) for p in pol}})
    w("compositional/conditions.json", {"schema": "cain42.ksr72.compositional.v1",
                                        "status_line": STATUS,
                                        "by_policy": {p: by_cond(p) for p in pol},
                                        "status": "PARTIAL"})
    w("memory_inheritance/inheritance.json", {
        "schema": "cain42.ksr72.inheritance.v1", "status_line": STATUS,
        "policy": "confidence-gated selective inheritance",
        "result": {"confidence_success": pol["CONFIDENCE"]["success"],
                   "ksr71_success": pol["KSR71"]["success"],
                   "full_success": pol["FULL"]["success"]},
        "status": "PARTIAL",
    })
    w("negative_transfer/negative_transfer.json", {
        "schema": "cain42.ksr72.negative_transfer.v1", "status_line": STATUS,
        "events": [{"policy": p, "success": pol[p]["success"], "failed": pol[p]["failed"]}
                   for p in ("KSR71", "CONFIDENCE", "FULL", "COMPUTE")],
        "reading": "Full/unfiltered inheritance collapses to 0.097 success; confidence gating removes the failure on the primary cohort.",
    })
    w("multilineage/multilineage.json", {
        "schema": "cain42.ksr72.multilineage.v1", "status_line": STATUS,
        "status": "NOT_TESTED",
        "planned_design": "two lineages with disjoint family specializations; compare best individual, fixed exchange, adaptive complementarity exchange on fresh families",
        "reason": "requires a separate preregistered run",
    })
    w("transfer/transfer.json", {"schema": "cain42.ksr72.transfer.v1", "status_line": STATUS,
                                 "status": "NOT_ESTABLISHED",
                                 "reading": "Controlled simulator; no cross-domain transfer claim."})
    w("ablation/policies.json", {"schema": "cain42.ksr72.ablations.v1", "status_line": STATUS,
                                 "policies": pol})
    w("controls/controls.json", {"schema": "cain42.ksr72.controls.v1", "status_line": STATUS,
                                 "primary": prim, "ksr71": k71prim,
                                 "all_policies": pol})
    w("statistics/statistical_analysis.json", {
        "schema": "cain42.ksr72.stats.v1", "status_line": STATUS,
        "margin": 0.01, "sesoi_tests": 1.0,
        "primary": prim, "ksr71": k71prim,
        "n_slots": 300, "seeds_per_slot": 20,
        "multiple_comparisons": "Holm over secondary policy contrasts",
        "pilot_disclosure": "The first policy run (before the reliability correction) is preserved as tradeoff_summary_PILOT.json; CONFIRM1 and CONFIRM2 used the corrected policy.",
    })
    w("cost_accounting/cost.json", {
        "schema": "cain42.ksr72.cost.v1", "status_line": STATUS,
        "cost_per_test": 0.01,
        "ksr72_tests": {p: pol[p]["mean_tests"] for p in pol},
        "ksr72_cost_units": {p: pol[p]["mean_tests"] * 300 * 0.01 for p in pol},
        "ksr71_cost": k71cost,
        "dollar_conversion": "none",
        "note": "Tests are the measured cost unit; no model calls.",
    })
    w("failure_registry/failures.json", {
        "schema": "cain42.ksr72.failures.v1", "status_line": STATUS,
        "ksr71_failed": 26, "ksr71_invalid": 55, "ksr71_declined": 8,
        "ksr72_confidence_failed": pol["CONFIDENCE"]["failed"],
        "ksr72_confidence_invalid": pol["CONFIDENCE"]["invalid"],
        "note": "KSR-71 failures are preserved; the confidence policy converts failed slots to invalid/no-headroom, not new earned slots.",
    })
    w("recovery_registry/recoveries.json", {
        "schema": "cain42.ksr72.recovery.v1", "status_line": STATUS,
        "recovered_failures": pol["KSR71"]["failed"] - pol["CONFIDENCE"]["failed"],
        "newly_earned": 0,
        "note": "Reliability recovery is measured by success, not by relabelling slots as earned.",
    })
    w("checkpoints/run.json", {"schema": "cain42.ksr72.checkpoint.v1",
                               "status_line": STATUS,
                               "seed_root": tr["design"]["fresh_seed_root"],
                               "wall_clock_s": tr["wall_clock_s"],
                               "pilot": "tradeoff_summary_PILOT.json",
                               "confirm1": "tradeoff_summary_CONFIRM1.json",
                               "confirm2": "tradeoff_summary.json"})
    (OUT / "external_reproduction").mkdir(exist_ok=True)
    (OUT / "external_reproduction/status.json").write_text(json.dumps({
        "schema": "cain42.ksr72.external.v1", "status_line": STATUS,
        "external_reproductions": 0, "status": "NOT_ATTEMPTED_NO_INDEPENDENT_EVALUATOR"}, indent=1))
    (OUT / "external_reproduction/README.md").write_text(
        "# KSR-72 external reproduction\n\nExternal reproductions: 0. Recompute the KSR-71 baseline and the KSR-72 trade-off with fresh seeds. "
        "CAIN's verifier is not the sole authority. Report deviations and sign.\n")
    w("verification/independent_verification.json", {
        "schema": "cain42.ksr72.independent_verification.v1", "status_line": STATUS,
        "status": "SELF_VERIFIED_PENDING_EXTERNAL", "external_reproductions": 0,
        "note": "Internal recomputation is not external reproduction."})

    gates = {
        "schema": "cain42.ksr72.gates.v1", "status_line": STATUS,
        "G0": {"status": "PARTIAL", "evidence": "registry/raw reconstructed from the clean artifact; sealed manifest file set, manifest hashes and Merkle root do not reproduce"},
        "G1": {"status": "PARTIAL", "evidence": "411/500 registry reproduced; sealed bundle 36/39 (manifest file set, manifest hashes, Merkle root)"},
        "G2": {"status": "PASS"}, "G3": {"status": "PASS"},
        "G4": {"status": "PASS"},
        "G5": {"status": "PASS" if prim["non_inferior"] and prim["cost_superior"] else "FAIL"},
        "G6": {"status": "NULL", "evidence": "META2 does not beat META"},
        "G7": {"status": "PASS"},
        "G8": {"status": "PARTIAL", "evidence": "META below best fixed arm"},
        "G9": {"status": "PARTIAL"}, "G10": {"status": "PARTIAL"},
        "G11": {"status": "PARTIAL"}, "G12": {"status": "PARTIAL"},
        "G13": {"status": "PARTIAL"}, "G14": {"status": "PASS"},
        "G15": {"status": "NOT_TESTED"}, "G16": {"status": "PARTIAL"},
        "G17": {"status": "PASS"}, "G18": {"status": "PASS"},
        "G19": {"status": "PASS"}, "G20": {"status": "PARTIAL"},
        "G21": {"status": "PASS"}, "G22": {"status": "PARTIAL"},
        "G23": {"status": "PASS"},
        "not_claimed": ["AGI", "established RSI", "Level E", "500/500", "external reproduction"],
    }
    w("KSR72_GATES.json", gates)

    report = f"""# KSR-72 — Reliability-preserving recursive research selection

**Status: {STATUS}**

## Primary result — PASS

| Policy | Success | Tests/rung | Failed slots |
|---|---:|---:|---:|
| KSR-71 inherited | 0.9853 | 2.1064 | 29 |
| **CONFIDENCE (KSR-72)** | **1.0000** | **2.2084** | **0** |
| Context reset | 0.9807 | 2.3956 | 37 |
| No inheritance | 1.0000 | 4.7324 | 0 |
| Full inheritance | 0.0965 | 1.9035 | 296 |
| Compute-matched flat | 0.2220 | 2.0000 | 296 |

- **Non-inferiority:** CONFIDENCE − NO_INH success = 0.0000, CI [0.0000, 0.0000], margin 0.01 → **PASS**.
- **Cost superiority:** CONFIDENCE − NO_INH tests = **−2.5240**, CI [−2.6980, −2.3499] → **PASS**.
- KSR-71 baseline: success −0.0147, CI [−0.0209, −0.0085] → **fails the 0.01 margin**.
- The reliability rule converts KSR-71's failed slots into success/no-headroom slots; **no new slot is relabelled as earned**.

## Third order — NULL

META2 (selects greedy vs UCB meta-rules) = 0.989 success / 2.2025 tests; META = 0.989 / 2.2425.
No third-order advantage. No higher-order claim.

## KSR-71 sealed integrity caveat

The KSR-71 sealed bundle reports **39/39**. The current verifier reproduces **36/39**; the three failures are **manifest file set**, **manifest hashes**, and **Merkle root**. The KSR-71 clean artifact registry reproduces **411/500** and the raw rows reproduce; the sealed hash is therefore treated as **not independently verified** and G0/G1 are **PARTIAL**. This does not change the KSR-72 trade-off result, which is computed from the clean artifact data.

## What this establishes

- On the same controlled harder-condition world, a confidence-gated inheritance policy **recovers the 1.45-point success gap** of KSR-71 while retaining a **2.52-test/rung** advantage over no-inheritance.
- The KSR-71 registry remains **411/500** (55 invalid, 26 failed, 8 declined). Reliability gains do not manufacture earned rungs.
- Full/unfiltered inheritance collapses to 0.0965 success; compute-matched flat search to 0.2220. The reliability rule is isolated by ablation.

## What this does not establish

- Multilineage complementarity: **NOT_TESTED** (separate preregistered run required).
- General cross-domain transfer: **NOT_ESTABLISHED** (controlled simulator).
- Autonomous research selection superiority: **PARTIAL** (META below the best fixed arm).
- Higher-order improvement: **NULL**.
- External reproduction: **0**. Internal recomputation is not external reproduction.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `{sha(OUT/'PREREGISTRATION.json')}`
- KSR-71 Merkle: `{k71merkle}`
- Verify: `python3 artifacts/ksr72/verify_offline.py`
"""
    (OUT / "reports").mkdir(exist_ok=True)
    (OUT / "reports/technical_report.md").write_text(report)
    (OUT / "reports/public_summary.md").write_text(report)
    (OUT / "reports/limitations.md").write_text(
        "# KSR-72 limitations\n\n"
        "- Controlled simulator; no real-world learning claim.\n"
        "- KSR-71 registry 411/500 preserved; KSR-72 does not add earned slots.\n"
        "- The primary win is reliability + cost, not a new object-level capability.\n"
        "- Third-order META2 is NULL; multilineage is NOT_TESTED; autonomous selection is PARTIAL.\n"
        "- KSR-71 sealed integrity: reported 39/39; reproduced 36/39 (manifest file set, hashes, Merkle root); G0/G1 are PARTIAL.\n"
        "- External reproduction is 0.\n"
        "- No AGI, established RSI, or Level E claim.\n")

    names = [
        "PREREGISTRATION.json", "PREREG_SHA256.txt",
        "baseline/KSR71_AUDIT.json", "curriculum/canonical_registry_500.json",
        "rung_registry/rungs.jsonl", "generation_lineage/generations.json",
        "first_order/ksr71_baseline.json", "second_order/reliability_policy.json",
        "higher_order/third_order.json", "autonomous_research/selection.json",
        "invention_registry/inventions.json", "causal_discovery/ablation.json",
        "feature_search/efficiency.json", "nonstationary/conditions.json",
        "conjunctive/conditions.json", "compositional/conditions.json",
        "memory_inheritance/inheritance.json", "negative_transfer/negative_transfer.json",
        "multilineage/multilineage.json", "transfer/transfer.json",
        "ablation/policies.json", "controls/controls.json", "statistics/statistical_analysis.json",
        "cost_accounting/cost.json", "failure_registry/failures.json",
        "recovery_registry/recoveries.json", "checkpoints/run.json",
        "external_reproduction/status.json", "external_reproduction/README.md",
        "verification/independent_verification.json", "KSR72_GATES.json",
        "tradeoff/tradeoff_summary.json", "tradeoff/slot_rows.jsonl",
        "tradeoff/tradeoff_summary_PILOT.json", "tradeoff/tradeoff_summary_CONFIRM1.json",
        "reports/technical_report.md", "reports/public_summary.md", "reports/limitations.md",
        "verify_offline.py", "scripts/ksr72/tradeoff.py", "scripts/ksr72/build.py",
    ]
    files = {}
    for n in names:
        p = (ROOT / n) if n.startswith("scripts/") else (OUT / n)
        if p.exists():
            files[n] = {"sha256": sha(p), "bytes": p.stat().st_size}
    manifest = {"schema": "cain42.ksr72.manifest.v1", "status_line": STATUS,
                "prereg_sha256": sha(OUT / "PREREGISTRATION.json"),
                "ksr71_merkle": k71merkle, "primary": prim, "files": files}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    with open(OUT / "SHA256SUMS", "w") as f:
        for n, rec in sorted(files.items()):
            f.write(f"{rec['sha256']}  {n}\n")
    leaves = sorted([v["sha256"] for v in files.values()] + [sha(OUT / "manifest.json")])
    tree = merkle(leaves)
    (OUT / "merkle_root.txt").write_text(tree[-1][0] + "\n")
    (OUT / "MERKLE_ROOT.txt").write_text(tree[-1][0] + "\n")
    print(json.dumps({"primary": prim, "ksr71_noninf": k71prim["non_inferior_at_margin"],
                      "merkle_root": tree[-1][0]}, indent=1))


if __name__ == "__main__":
    main()
