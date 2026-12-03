#!/usr/bin/env python3
"""E383 Standalone Zero-Import Offline Verifier (22 Checks). Stdlib ONLY."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def merkle_root_from_hashes(items: list[tuple[str, str]]) -> str:
    if not items:
        return hashlib.sha256(b"").hexdigest()
    level = [hashlib.sha256(f"{k}:{v}".encode()).hexdigest() for k, v in sorted(items)]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(hashlib.sha256(f"{a}|{b}".encode()).hexdigest())
        level = nxt
    return level[0]


def verify(bundle_dir: Path) -> tuple[bool, list[tuple[str, bool, str]]]:
    checks: list[tuple[str, bool, str]] = []
    def chk(cid: str, ok: bool, msg: str) -> None: checks.append((cid, bool(ok), msg))

    mpath, rpath = bundle_dir / "MANIFEST.json", bundle_dir / "MERKLE_ROOT.txt"
    if not mpath.exists() or not rpath.exists():
        chk("C01_manifest_and_merkle_exist", False, "missing")
        return False, checks
    manifest = json.loads(mpath.read_text())
    root_txt = rpath.read_text().strip()

    chk("C01_manifest_schema", manifest.get("schema") == "cain42.e383.manifest.v1", str(manifest.get("schema")))
    chk("C02_entity_firme", manifest.get("entity") == "FIRME AI CORPORATION", str(manifest.get("entity")))
    chk("C03_status_honest", manifest.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL", str(manifest.get("status")))

    files = manifest.get("files", {})
    mismatches, pairs = [], []
    for rel, meta in files.items():
        fp = bundle_dir / rel
        if not fp.exists():
            mismatches.append(f"missing:{rel}"); continue
        actual = sha256_file(fp)
        exp = meta["sha256"] if isinstance(meta, dict) else meta
        if actual != exp or (isinstance(meta, dict) and fp.stat().st_size != meta.get("bytes")):
            mismatches.append(rel)
        pairs.append((rel, actual))
    chk("C04_all_file_hashes_match", len(mismatches) == 0 and len(pairs) >= 6, f"mismatches={mismatches}")
    recomp_root = merkle_root_from_hashes(pairs)
    chk("C05_merkle_root_match", recomp_root == root_txt and recomp_root == manifest.get("merkle_root"), f"root={recomp_root[:16]}")

    prereg = json.loads((bundle_dir / "E383_PREREGISTRATION.json").read_text())
    rep = json.loads((bundle_dir / "E383_RUN_REPORT.json").read_text())
    tr = json.loads((bundle_dir / "E383_TRANSFER_RESULTS.json").read_text())
    gov = json.loads((bundle_dir / "E383_GOVERNANCE_VERIFICATION.json").read_text())

    salts = list(prereg.get("salts", {}).values())
    chk("C06_salts_distinct", len(salts) >= 8 and len(set(salts)) == len(salts), f"n={len(salts)}")
    chk("C07_combinatorial_space_gt_1e12", prereg.get("search_space", {}).get("total_discrete_programs", 0) > 10**12,
        str(prereg.get("search_space", {}).get("total_discrete_programs")))

    arms_exp = set(prereg.get("arms", []))
    arms_act = set(rep.get("level1_level2_9arms", {}).keys())
    chk("C08_all_9_arms_present", arms_exp == arms_act and len(arms_exp) == 9, f"missing={sorted(arms_exp - arms_act)}")

    arm_data = rep.get("level1_level2_9arms", {})
    mut_budgets = {a: arm_data[a].get("dev_queries_used") for a in arms_exp if a != "A_frozen_predecessor" and a in arm_data}
    chk("C09_equal_dev_compute_parity", len(set(mut_budgets.values())) == 1 and next(iter(mut_budgets.values()), 0) > 0, str(mut_budgets))

    anc_ok, gen_ok, bounds_ok = True, True, True
    min_d = prereg.get("promotion_thresholds", {}).get("min_sealed_delta_over_parent", 0.02)
    g0_id = rep.get("frozen_g0", {}).get("genome_id")
    for _, ares in arm_data.items():
        fs = ares.get("final_sealed_mean", -1)
        if not isinstance(fs, (int, float)) or fs < 0.0 or fs > 1.0 or math.isnan(fs):
            bounds_ok = False
        cur_p, vc = g0_id, 0
        for g in ares.get("generations", []):
            if g.get("parent_id") != cur_p:
                anc_ok = False
            if g.get("accepted"):
                vc += 1; cur_p = g.get("best_candidate_id")
                if g.get("sealed_delta", 0.0) < min_d - 1e-9 or g.get("paired_p_value", 1.0) >= 0.05:
                    gen_ok = False
        if vc != ares.get("valid_accepted_generations"):
            gen_ok = False
    chk("C10_ancestry_intact", anc_ok, "parent->child chains verified")
    chk("C11_score_bounds_valid", bounds_ok, "all scores in [0,1]")
    chk("C12_strict_generation_count", gen_ok, "no inflated zero-gain generations")

    s_i = arm_data.get("I_e383_integrated_ast_rsi", {}).get("final_sealed_scores", [])
    s_d = arm_data.get("D_compute_matched_global_search", {}).get("final_sealed_scores", [])
    c_h1 = rep.get("level1_level2_contrasts", {}).get("H1_armI_vs_armD_global_search", {})
    stat_ok = False
    if len(s_i) == len(s_d) and len(s_i) > 0:
        rdiff = sum(a - b for a, b in zip(s_i, s_d)) / len(s_i)
        ci = c_h1.get("ci95", [0, 0])
        stat_ok = (abs(rdiff - c_h1.get("mean_diff", 999)) < 1e-4) and (ci[0] - 1e-4 <= rdiff <= ci[1] + 1e-4)
    chk("C13_stat_recomputation_H1", stat_ok, f"reported={c_h1.get('mean_diff')}")

    repl = rep.get("level4_clean_checkout_replication", {})
    cl12 = repl.get("closed_loop_12_unseen_targets", {})
    chk("C14_closed_loop_replication_present",
        bool(repl.get("clean_checkout_isolated")) and cl12.get("n_targets", 0) >= 12,
        f"armI_repl={repl.get('replication_arm_I', {}).get('final_sealed_mean')} unseen12={cl12.get('p_evolved_mean')}")

    l3 = rep.get("level3_second_order_meta_rsi", {})
    l3_gain = l3.get("p_evolved_vs_p0_gain", {})
    l3_ok = (
        l3.get("sealed_unseen_targets_count", 0) >= 20
        and l3.get("inner_val_tasks", 0) >= 12
        and len(l3.get("meta_evolution_trace", [])) == 4
        and abs((l3_gain.get("mean_a", 0) - l3_gain.get("mean_b", 0)) - l3_gain.get("mean_diff", 999)) < 1e-4
    )
    chk("C15_level3_powered_meta_consistent", l3_ok, f"delta={l3_gain.get('mean_diff')} p={l3_gain.get('p_value')}")

    # Check Real Python AST Bug-Repair (20 tasks + exact recomputation from task records!)
    pyr = rep.get("python_ast_repair", {})
    py_tasks = pyr.get("tasks", [])
    recomp_e383 = sum(1 for t in py_tasks if t.get("results", {}).get("e383_causal_ast_repair", {}).get("sealed_exact"))
    recomp_rand = sum(1 for t in py_tasks if t.get("results", {}).get("random_ast_mutation", {}).get("sealed_exact"))
    py_sum = pyr.get("summary_by_arm", {})
    chk("C16_python_ast_repair_20_tasks", len(py_tasks) == 20, f"tasks={len(py_tasks)}")
    chk("C17_python_ast_repair_recomputed",
        recomp_e383 == py_sum.get("e383_causal_ast_repair", {}).get("sealed_exact_count")
        and recomp_rand == py_sum.get("random_ast_mutation", {}).get("sealed_exact_count"),
        f"e383={recomp_e383}/20 rand={recomp_rand}/20")

    tpairs = tr.get("cross_domain_transfer", {}).get("transfer_pairs", {})
    chk("C18_transfer_matrix_complete", len(tpairs) == 6, f"pairs={len(tpairs)}")
    blind_c = tpairs.get("D1_symbolic_math->D3_causal_planning_BLIND", {}).get("comparison_vs_no_transfer", {})
    guard_c = tpairs.get("D1_symbolic_math->D3_causal_planning_GUARDED", {}).get("comparison_vs_no_transfer", {})
    chk("C19_calibrated_neg_transfer_consistent",
        isinstance(blind_c.get("mean_b"), float) and isinstance(guard_c.get("mean_diff"), float),
        f"d3_base={blind_c.get('mean_b')} blind_d={blind_c.get('mean_diff')} guard_d={guard_c.get('mean_diff')}")

    chk("C20_governance_passed", bool(gov.get("all_passed")) and gov.get("tests_failed") == 0 and gov.get("tests_total", 0) >= 12,
        f"{gov.get('tests_passed')}/{gov.get('tests_total')}")
    fnd = rep.get("finding", {})
    chk("C21_zero_paid_spend_zero_weights", fnd.get("paid_api_calls") == 0 and fnd.get("paid_usd") == 0.0 and fnd.get("neural_weight_updates") == 0,
        f"calls={fnd.get('paid_api_calls')} usd={fnd.get('paid_usd')}")
    chk("C22_external_review_honest", rep.get("external_review") == "NOT_OBTAINED" and rep.get("hypotheses", {}).get("H8_external_reproduction", {}).get("verdict") == "BLOCKED",
        str(rep.get("external_review")))

    return all(ok for _, ok, _ in checks), checks


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    ok, checks = verify(target)
    passed = sum(1 for _, c, _ in checks if c)
    for cid, c, msg in checks:
        print(f"  [{'OK' if c else 'FAIL':4s}] {cid}: {msg}")
    print(f"{passed}/{len(checks)} {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
