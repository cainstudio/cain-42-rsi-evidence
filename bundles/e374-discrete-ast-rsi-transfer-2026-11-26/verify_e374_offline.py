#!/usr/bin/env python3
"""E374 Standalone Zero-Import Offline Verifier.

Imports Python standard library ONLY (zero CAIN or E374.engine imports).
Accepts bundle directory as positional argument (compatible with seal_publications.py):
    python3 -I verify_e374_offline.py <bundle_dir>
"""
from __future__ import annotations

import hashlib
import json
import math
import os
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

    def chk(cid: str, ok: bool, msg: str) -> None:
        checks.append((cid, bool(ok), msg))

    mpath = bundle_dir / "MANIFEST.json"
    rpath = bundle_dir / "MERKLE_ROOT.txt"
    if not mpath.exists() or not rpath.exists():
        chk("C01_manifest_and_merkle_exist", False, "missing MANIFEST.json or MERKLE_ROOT.txt")
        return False, checks

    try:
        manifest = json.loads(mpath.read_text())
        root_txt = rpath.read_text().strip()
    except Exception as e:
        chk("C01_manifest_parse", False, str(e))
        return False, checks

    chk("C01_manifest_schema", manifest.get("schema") == "cain42.e374.manifest.v1", str(manifest.get("schema")))
    chk("C02_entity_firme", manifest.get("entity") == "FIRME AI CORPORATION", str(manifest.get("entity")))
    chk("C03_status_honest", manifest.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL", str(manifest.get("status")))

    files = manifest.get("files", {})
    mismatches = []
    pairs = []
    for rel, meta in files.items():
        fp = bundle_dir / rel
        if not fp.exists():
            mismatches.append(f"missing:{rel}")
            continue
        actual = sha256_file(fp)
        exp = meta["sha256"] if isinstance(meta, dict) else meta
        if actual != exp:
            mismatches.append(f"hash:{rel}")
        if isinstance(meta, dict) and fp.stat().st_size != meta.get("bytes"):
            mismatches.append(f"size:{rel}")
        pairs.append((rel, actual))
    chk("C04_all_file_hashes_match", len(mismatches) == 0 and len(pairs) >= 6, f"mismatches={mismatches}")

    recomp_root = merkle_root_from_hashes(pairs)
    chk("C05_merkle_root_match", recomp_root == root_txt and recomp_root == manifest.get("merkle_root"), f"root={recomp_root[:16]}")

    # Load core evidence files
    try:
        prereg = json.loads((bundle_dir / "E374_PREREGISTRATION.json").read_text())
        rep = json.loads((bundle_dir / "E374_RUN_REPORT.json").read_text())
        tr = json.loads((bundle_dir / "E374_TRANSFER_RESULTS.json").read_text())
        gov = json.loads((bundle_dir / "E374_GOVERNANCE_VERIFICATION.json").read_text())
    except Exception as e:
        chk("C06_load_evidence", False, str(e))
        return False, checks

    salts = list(prereg.get("salts", {}).values())
    chk("C06_salts_distinct", len(salts) >= 7 and len(set(salts)) == len(salts), f"n={len(salts)}")
    chk("C07_combinatorial_space_gt_1e12", prereg.get("search_space", {}).get("total_discrete_programs", 0) > 10**12,
        str(prereg.get("search_space", {}).get("total_discrete_programs")))

    arms_exp = set(prereg.get("arms", []))
    arms_act = set(rep.get("level1_level2_9arms", {}).keys())
    chk("C08_all_9_arms_present", arms_exp == arms_act and len(arms_exp) == 9, f"missing={sorted(arms_exp - arms_act)}")

    arm_data = rep.get("level1_level2_9arms", {})
    mut_budgets = {a: arm_data[a].get("dev_queries_used") for a in arms_exp if a != "A_frozen_predecessor" and a in arm_data}
    chk("C09_equal_dev_compute_parity", len(set(mut_budgets.values())) == 1 and next(iter(mut_budgets.values()), 0) > 0, str(mut_budgets))

    # Ancestry & promotion rule check
    anc_ok = True
    gen_ok = True
    bounds_ok = True
    min_d = prereg.get("promotion_thresholds", {}).get("min_sealed_delta_over_parent", 0.02)
    g0_id = rep.get("frozen_g0", {}).get("genome_id")
    for aname, ares in arm_data.items():
        fs = ares.get("final_sealed_mean", -1)
        if not isinstance(fs, (int, float)) or fs < 0.0 or fs > 1.0 or math.isnan(fs):
            bounds_ok = False
        cur_p = g0_id
        vc = 0
        for g in ares.get("generations", []):
            if g.get("parent_id") != cur_p:
                anc_ok = False
            if g.get("accepted"):
                vc += 1
                cur_p = g.get("best_candidate_id")
                if g.get("sealed_delta", 0.0) < min_d - 1e-9 or g.get("paired_p_value", 1.0) >= 0.05:
                    gen_ok = False
        if vc != ares.get("valid_accepted_generations"):
            gen_ok = False
    chk("C10_ancestry_intact", anc_ok, "parent->child links verified")
    chk("C11_score_bounds_valid", bounds_ok, "all scores in [0,1]")
    chk("C12_strict_generation_count", gen_ok, "no inflated zero-gain generations")

    # Statistical recomputation of primary H1 contrast (Arm I vs Arm D global search)
    s_i = arm_data.get("I_e374_integrated_ast_rsi", {}).get("final_sealed_scores", [])
    s_d = arm_data.get("D_compute_matched_global_search", {}).get("final_sealed_scores", [])
    c_h1 = rep.get("level1_level2_contrasts", {}).get("H1_armI_vs_armD_global_search", {})
    stat_ok = False
    if len(s_i) == len(s_d) and len(s_i) > 0:
        rdiff = sum(a - b for a, b in zip(s_i, s_d)) / len(s_i)
        ci = c_h1.get("ci95", [0, 0])
        stat_ok = (abs(rdiff - c_h1.get("mean_diff", 999)) < 1e-4) and (ci[0] - 1e-4 <= rdiff <= ci[1] + 1e-4)
    chk("C13_stat_recomputation_H1", stat_ok, f"reported={c_h1.get('mean_diff')}")

    # Check clean-checkout replication & Level-3 meta-RSI present
    repl = rep.get("level4_clean_checkout_replication", {})
    chk("C14_clean_checkout_replication", bool(repl.get("clean_checkout_isolated")) and isinstance(repl.get("replication_arm_I", {}).get("final_sealed_mean"), float),
        f"armI_repl={repl.get('replication_arm_I', {}).get('final_sealed_mean')}")

    l3 = rep.get("level3_second_order_meta_rsi", {})
    chk("C15_level3_meta_present", l3.get("sealed_unseen_targets_count", 0) >= 16, f"targets={l3.get('sealed_unseen_targets_count')}")

    # Check transfer & capability results present and bounded
    tpairs = tr.get("cross_domain_transfer", {}).get("transfer_pairs", {})
    chk("C16_transfer_matrix_complete", len(tpairs) == 6, f"pairs={len(tpairs)}")

    # Governance & Zero paid spend & External review honesty
    chk("C17_governance_passed", bool(gov.get("all_passed")) and gov.get("tests_failed") == 0 and gov.get("tests_total", 0) >= 12,
        f"{gov.get('tests_passed')}/{gov.get('tests_total')}")
    fnd = rep.get("finding", {})
    chk("C18_zero_paid_spend_zero_weights", fnd.get("paid_api_calls") == 0 and fnd.get("paid_usd") == 0.0 and fnd.get("neural_weight_updates") == 0,
        f"calls={fnd.get('paid_api_calls')} usd={fnd.get('paid_usd')}")
    chk("C19_external_review_honest", rep.get("external_review") == "NOT_OBTAINED" and rep.get("hypotheses", {}).get("H8_external_reproduction", {}).get("verdict") == "BLOCKED",
        str(rep.get("external_review")))

    all_ok = all(ok for _, ok, _ in checks)
    return all_ok, checks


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
