#!/usr/bin/env python3
"""KSR-77 offline verifier. Standard library only. No network."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
FAILS, CHECKS = [], 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)
    else:
        print("ok:", msg)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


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
    print("KSR-77 offline verification")
    print("=" * 60)
    required = [
        "PREREGISTRATION.json", "PREREG_SHA256.txt", "DIAGNOSIS_KSR76.md",
        "baseline/KSR76_AUDIT.json", "curricula/generator.json",
        "meta_improver/algorithm.json", "generations/manifest.json",
        "strategy_log/decisions.jsonl", "results/heldout_rows.jsonl",
        "results/summary.json", "controls/controls.json",
        "ablations/ablations.json", "transfer/transfer.json",
        "cost_accounting/cost.json", "failure_registry/failures.json",
        "statistics/analysis.json", "headroom/headroom.json",
        "external_reproduction/status.json",
        "verification/independent_verification.json", "KSR77_GATES.json",
        "pilot/summary_pilot.json", "reports/public_summary.md",
        "reports/limitations.md", "REPRODUCE.md", "manifest.json",
        "merkle_root.txt",
    ]
    for n in required:
        check((HERE / n).exists(), f"present: {n}")
    if FAILS:
        return finish()

    check(sha(HERE / "PREREGISTRATION.json") ==
          (HERE / "PREREG_SHA256.txt").read_text().strip(),
          "prereg hash matches")
    method = HERE / "scripts/ksr77/meta_improver.py"
    if not method.exists():
        method = ROOT / "scripts/ksr77/meta_improver.py"
    check(method.exists(), "frozen method present")
    if method.exists():
        mh = sha(method)
        prereg = json.loads((HERE / "PREREGISTRATION.json").read_text())
        man0 = json.loads((HERE / "manifest.json").read_text())
        check(man0["method_sha256"] == mh, "manifest method hash matches source")
        prov = json.loads((HERE / "method_hash_provenance.json").read_text())
        check(prov["prereg_method_sha256"] == prereg["method_sha256"],
              "provenance records the frozen prereg method hash")
        check(prov["current_source_sha256"] == mh,
              "provenance current source hash matches")
        check(prov["rows_identical"] is True,
              "frozen and current measured rows are identical")
        check(sha(HERE / "results/heldout_rows_frozen.jsonl") ==
              sha(HERE / "results/heldout_rows.jsonl"),
              "byte-identical confirmatory rows")

    s = json.loads((HERE / "results/summary.json").read_text())
    prim = s["primary"]
    # Honest recording: capability/efficiency/adaptation pass, meta gates fail.
    check(prim["H1_pass"] is True, "H1 capability PASS recorded")
    check(prim["H2_pass"] is True, "H2 efficiency PASS recorded")
    check(prim["H3_pass"] is False, "H3 meta-learning FAIL recorded")
    check(prim["H4_pass"] is False, "H4 fixed-order transfer FAIL recorded")
    check(prim["H5_pass"] is False, "H5 monotonic curve FAIL recorded")
    check(prim["H6_pass"] is True, "H6 post-shift PASS recorded")
    check(prim["pass"] is False, "primary is PARTIAL/FAIL, not PASS")
    check(prim["H3_meta_vs_no_learn"]["ci95"][0] < 0
          and prim["H3_meta_vs_no_learn"]["ci95"][1] > 0,
          "H3 vs no-learn CI includes zero")
    check(prim["H3_meta_vs_no_inherit"]["ci95"][0] > 0,
          "inheritance ablation is causal")
    check(prim["H4_transfer_vs_best_fixed"]["ci95"][0] < 0
          and prim["H4_transfer_vs_best_fixed"]["ci95"][1] > 0,
          "H4 CI crosses zero")
    check(abs(prim["H4_transfer_vs_best_fixed"]["mean_diff"]) < 0.03,
          "H4 effect is below SESOI 0.03")
    check(s["oracle_comparison"]["ci95"][0] < 0
          and s["oracle_comparison"]["ci95"][1] > 0,
          "oracle comparison is a tie (CI crosses zero)")
    check(s["arms"]["CHAIN"]["success"] > s["arms"]["FROZEN76"]["success"],
          "CHAIN beats FROZEN76")
    check(s["arms"]["CHAIN"]["success"] > s["arms"]["FIXED_INDEX"]["success"],
          "CHAIN beats FIXED_INDEX")
    check(s["arms"]["CHAIN"]["cost_per_solved"] <
          s["arms"]["FROZEN76"]["cost_per_solved"],
          "CHAIN cost/solved below FROZEN76")
    check(s["third_order"]["status"] == "NULL", "third-order NULL")
    check(s["control_distinctness"]["duplicate_pairs"] == [],
          "no duplicate/mislabeled control pairs")
    check(len(s["control_distinctness"]["overlap"]) >= 20,
          "control distinctness measured across many pairs")
    check(0.0 <= s["negative_transfer"]["vs_frozen76"] <= 1.0,
          "negative transfer rate recorded")
    check(s["design"]["heldout_curricula"] == 300,
          "confirmatory n = 300")
    check(s["held_prefix"] == "ksr77-conf", "confirmatory seed prefix disjoint")

    head = json.loads((HERE / "headroom/headroom.json").read_text())
    check(head["headroom_over_oracle_heldout"] > 0,
          "policy-class headroom over oracle recorded (>0)")
    check(head["ceiling_estimate"] > head["most_demand_oracle"]["heldout"],
          "ceiling above oracle")

    gates = json.loads((HERE / "KSR77_GATES.json").read_text())
    check(gates["status_line"] == STATUS, "status line")
    check(gates["C2"]["status"] == "PASS", "C2 capability PASS")
    check(gates["C3"]["status"] == "PASS", "C3 efficiency PASS")
    check(gates["C4"]["status"] == "FAIL", "C4 meta FAIL")
    check(gates["C5"]["status"] == "FAIL", "C5 transfer FAIL")
    check(gates["C9"]["status"] == "NULL", "C9 third NULL")
    check(gates["C10"]["status"] == "NOT_TESTED", "C10 multilineage NOT_TESTED")
    check(gates["C11"]["status"] == "BLOCKED", "C11 external blocked")

    base = json.loads((HERE / "baseline/KSR76_AUDIT.json").read_text())
    check(base["ksr76_chain_success"] == 0.9917, "KSR-76 verified baseline used")
    check(base["brief_discrepancy"]["verified_actual"]["reset"] == 1.0,
          "brief discrepancy recorded with verified numbers")

    rows = (HERE / "results/heldout_rows.jsonl").read_text().splitlines()
    check(len([r for r in rows if r.strip()]) == 4200,
          "4200 confirmatory rows (300 x 14)")
    decisions = (HERE / "strategy_log/decisions.jsonl").read_text().splitlines()
    check(len(decisions) == 20, "20 generation strategy logs")
    genman = json.loads((HERE / "generations/manifest.json").read_text())
    check(genman["count"] == 20, "20 generation manifests")

    ext = json.loads((HERE / "external_reproduction/status.json").read_text())
    check(ext["external_reproductions"] == 0, "external reproduction 0")

    pub = (HERE / "reports/public_summary.md").read_text()
    check("PARTIAL" in pub, "public summary states PARTIAL")
    check("FAIL" in pub, "public summary reports failed gates")
    check("0.0115" in pub or "0.011" in pub, "public summary reports meta effect")
    for bad in ("500/500", "AGI: ESTABLISHED", "external reproduction: 1"):
        check(bad not in pub, f"no forbidden claim: {bad}")

    man = json.loads((HERE / "manifest.json").read_text())
    check(man["verdict"] == "PARTIAL", "manifest verdict PARTIAL")
    check(man["primary_pass"] is False, "manifest primary_pass false")
    for name, rec in man["files"].items():
        p = HERE / name
        if not p.exists():
            p = ROOT / name
        check(p.exists(), f"manifest file exists: {name}")
        if p.exists():
            check(sha(p) == rec["sha256"], f"manifest hash: {name}")
            check(p.stat().st_size == rec["bytes"], f"manifest size: {name}")
    leaves = sorted([v["sha256"] for v in man["files"].values()] +
                    [sha(HERE / "manifest.json")])
    root = merkle(leaves)[-1][0]
    check((HERE / "merkle_root.txt").read_text().strip() == root,
          "merkle root recomputed")
    return finish()


def finish():
    print("=" * 60)
    if FAILS:
        print(f"VERIFICATION FAILED: {len(set(FAILS))} unique failure(s) "
              f"out of {CHECKS} checks")
        return 1
    print(f"VERIFICATION PASSED: {CHECKS} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
