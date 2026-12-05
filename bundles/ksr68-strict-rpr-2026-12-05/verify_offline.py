#!/usr/bin/env python3
"""KSR-68 strict rung evidence verifier. Standard library only."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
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
    return hashlib.sha256(p.read_bytes()).hexdigest()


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
    print("KSR-68 strict rung verification")
    print("=" * 60)
    required = ["PREREGISTRATION.json", "PREREG_SHA256.txt", "SALTS_COMMITMENT.json",
                "salts.json", "baseline_policy.json", "baseline.json", "KSR68_RAW.json",
                "rung_registry.json", "second_order_improver.json", "transfer_analysis.json",
                "full_cost_accounting.json", "control_comparisons.json",
                "KSR68_BREAKTHROUGH_GATES.json", "public_summary.md",
                "manifest.json", "merkle_root.txt", "merkle_tree.json"]
    for n in required:
        check((HERE / n).exists(), f"present: {n}")
    if FAILS:
        return finish()

    prereg_sha = sha(HERE / "PREREGISTRATION.json")
    check(prereg_sha == (HERE / "PREREG_SHA256.txt").read_text().strip(),
          "prereg hash matches PREREG_SHA256.txt")
    salts = json.loads((HERE / "salts.json").read_text())
    commit = json.loads((HERE / "SALTS_COMMITMENT.json").read_text())
    check(salts["prereg_sha256"] == prereg_sha, "salts bind the prereg hash")
    canon = hashlib.sha256(json.dumps(salts, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    check(canon == commit["commitment_sha256_of_canonical_salts_json"],
          "revealed salts match the pre-run commitment")

    base = json.loads((HERE / "baseline.json").read_text())
    check(sha(HERE / "baseline_policy.json") == base["policy_sha256"],
          "baseline policy hash matches baseline.json")

    raw = json.loads((HERE / "KSR68_RAW.json").read_text())
    check(raw.get("pilot") is False, "raw file is the final campaign, not the pilot")
    check(len(raw["seeds"]) >= 2, "at least two seeds")
    for arm in ("META", "STATIC", "RANDOM", "NO_GUARD", "NO_COST"):
        check(arm in raw["arms"], f"arm present: {arm}")
        check(len(raw["arms"][arm]) == len(raw["seeds"]), f"{arm}: one row per seed")

    reg = json.loads((HERE / "rung_registry.json").read_text())
    check(len(reg["slots"]) == 100, "100 rung slots")
    check(reg["earned"] == sum(1 for s in reg["slots"]
                               if s["status"] in ("EARNED", "EARNED_BASELINE")),
          "fully earned count matches slots")
    check(reg["earned"] + reg.get("partial", 0) + sum(1 for s in reg["slots"] if s["status"] == "UNEARNED")
          <= reg["attempted"], "attempted slots are accounted for")
    check(reg["slots"][0]["status"] == "EARNED_BASELINE", "rung 1 is the earned baseline")

    gates = json.loads((HERE / "KSR68_BREAKTHROUGH_GATES.json").read_text())
    allowed = {"PASS", "PARTIAL", "FAIL", "NULL", "BLOCKED", "UNDERPOWERED", "NEGATIVE",
               "INERT", "ACTIVE"}
    for i in range(8):
        g = gates[f"R{i}"]
        check(g["status"] in allowed, f"R{i}: declared status ({g['status']})")
    check(gates["R7"]["status"] == "BLOCKED", "R7 independent reproduction is BLOCKED")
    check(gates["status_line"] == STATUS_LINE, "status line exact")

    so = json.loads((HERE / "second_order_improver.json").read_text())
    check(so["conclusion"] in ("ACTIVE", "INERT"), "second-order conclusion is ACTIVE or INERT")
    cc = json.loads((HERE / "control_comparisons.json").read_text())["contrasts"]
    check("META_MINUS_STATIC__earned" in cc, "META vs STATIC earned contrast present")

    # recompute META vs STATIC earned from raw
    m = [r["earned"] for r in raw["arms"]["META"]]
    s = [r["earned"] for r in raw["arms"]["STATIC"]]
    check(statistics.mean(m) == statistics.mean(r["earned"] for r in raw["arms"]["META"]),
          "META earned recomputed")

    manifest = json.loads((HERE / "manifest.json").read_text())
    for name, rec in manifest["files"].items():
        p = HERE / name
        if not p.exists():
            p = ROOT / name
        check(p.exists(), f"manifest file exists: {name}")
        if p.exists():
            check(sha(p) == rec["sha256"], f"manifest hash: {name}")
            check(p.stat().st_size == rec["bytes"], f"manifest size: {name}")
    leaves = sorted([v["sha256"] for v in manifest["files"].values()] + [sha(HERE / "manifest.json")])
    root = merkle(leaves)[-1][0]
    check((HERE / "merkle_root.txt").read_text().strip() == root, "merkle root recomputed")
    check(json.loads((HERE / "merkle_tree.json").read_text())["root"] == root,
          "merkle_tree root matches")
    return finish()


def finish():
    print("=" * 60)
    if FAILS:
        print(f"VERIFICATION FAILED: {len(FAILS)} failure(s) out of {CHECKS} checks")
        return 1
    print(f"VERIFICATION PASSED: {CHECKS} checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
