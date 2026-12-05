#!/usr/bin/env python3
"""KSR-70 recovery: fresh-seed attempts on the 15 unresolved KSR-69 slots.

Slots 101-105 (expansion), 109/111/112 (nonstationarity), 113-116 (declined
ambiguity), 117-119 (conjunction) are re-attempted with a stronger procedure set
(depth 5, full/mix representations, all actions) and a fresh KSR-70 salt.

Parent = frozen first-order procedure (KSR-69 FROZEN_PROC), a strong fixed
baseline. A recovery earns only if the candidate beats it on fresh confirmatory
tasks with the same A1-A6 gates as KSR-69. A declined slot is upheld unless the
stronger procedure earns; otherwise the decline was correct.

Writes artifacts/ksr70/recovery/.
"""
from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "ksr69"))
import engine as E  # noqa: E402
import run as K69  # noqa: E402

OUT = ROOT / "artifacts" / "ksr70" / "recovery"
STATUS = E.STATUS
SEED = "ksr70-recovery-1"

# Condition class per unresolved slot, derived from the KSR-69 registry.
SLOT_BLOCK = {
    101: "cubic", 102: "cubic_dense", 103: "cubic", 104: "cubic_dense", 105: "cubic",
    109: "quad", 111: "quad_mixed", 112: "quad",
    113: "asym", 114: "dense", 115: "asym", 116: "dense",
    117: "cubic_asym", 118: "quad_cubic", 119: "cubic_asym",
}
ORIGINAL_STATUS = {
    101: "FAIL", 102: "FAIL", 103: "FAIL", 104: "FAIL", 105: "FAIL",
    109: "FAIL", 111: "FAIL", 112: "FAIL",
    113: "DECLINED_CORRECT", 114: "DECLINED_CORRECT",
    115: "DECLINED_CORRECT", 116: "DECLINED_CORRECT",
    117: "FAIL", 118: "FAIL", 119: "FAIL",
}
# Stronger KSR-70 procedures: deeper trees and the full/mixed representation.
EXTRA_PROCEDURES = [
    (5, "full", "all", 10),
    (5, "mix", "all", 10),
    (4, "full", "all", 8),
    (4, "mix", "all", 8),
    (5, "base", "all", 10),
]


def block_map():
    return {name: (families, limitation) for name, families, limitation in K69.BLOCKS}


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "recovery_rows.jsonl").write_text("")
    blocks = block_map()
    rows = []
    print("KSR-70 recovery start", flush=True)
    for slot in sorted(SLOT_BLOCK):
        block = SLOT_BLOCK[slot]
        families, limitation = blocks[block]
        seed = f"{SEED}|slot{slot}|{block}"
        dev_train = E.build_batteries(f"{seed}|devtrain", 20, E.DEV_FAMILIES)
        dev_val = E.build_batteries(f"{seed}|devval", 10, E.DEV_FAMILIES)
        btrain = E.build_batteries(f"{seed}|train", 4, families)
        bval = E.build_batteries(f"{seed}|val", 2, families)
        bconf = E.build_batteries(f"{seed}|confirm", max(4, 320 // len(families)), families)
        retention = E.build_retention(f"{seed}|ret")
        unfamiliar = E.build_unfamiliar(f"{seed}|unf")
        parent = K69.build_proc(K69.FROZEN_PROC, btrain + dev_train)
        scored = []
        for proc in list(K69.PROCEDURES) + EXTRA_PROCEDURES:
            try:
                tree = K69.build_proc(proc, btrain + dev_train)
                scored.append((E.mean_tree(tree, bval), proc, tree))
            except Exception as exc:  # preserve construction failures
                scored.append((-1e9, proc, None))
                print("proc failed", proc, exc, flush=True)
        scored.sort(key=lambda x: -x[0])
        val_score, proc, cand = scored[0]
        if cand is None:
            cand = parent
        st = K69.paired_task(cand, parent, bconf)
        st_ret = K69.paired_task(cand, parent, retention)
        st_unf = K69.paired_task(cand, parent, unfamiliar)
        cost_units = 2 * (len(btrain) + len(bval) + len(bconf) + len(retention) + len(unfamiliar))
        gain_per_1k = st["mean_diff"] / (cost_units / 1000.0) if cost_units else 0.0
        passed = (st["mean_diff"] >= E.SESOI and st["ci95"][0] > 0
                  and st["mde80"] <= E.SESOI
                  and st_ret["mean_diff"] >= -E.RETENTION_TOL
                  and st_unf["mean_diff"] >= -E.RETENTION_TOL
                  and gain_per_1k >= E.COST_PER_1000_MIN)
        reasons = []
        if st["mean_diff"] < E.SESOI:
            reasons.append("target_gain_below_sesoi")
        if st["ci95"][0] <= 0:
            reasons.append("target_ci_includes_zero")
        if st["mde80"] > E.SESOI:
            reasons.append("underpowered")
        if st_ret["mean_diff"] < -E.RETENTION_TOL:
            reasons.append("retention_loss")
        if st_unf["mean_diff"] < -E.RETENTION_TOL:
            reasons.append("unfamiliar_loss")
        if gain_per_1k < E.COST_PER_1000_MIN:
            reasons.append("cost_gate")
        if passed:
            status = "RECOVERED_EARNED"
        elif ORIGINAL_STATUS[slot] == "DECLINED_CORRECT":
            status = "DECLINE_UPHELD"
        elif st["mean_diff"] > 0:
            status = "PARTIAL"
        else:
            status = "STILL_FAILED"
        rows.append({
            "slot": slot, "original_status": ORIGINAL_STATUS[slot],
            "condition": block, "limitation": limitation,
            "candidate_procedure": {"depth": proc[0], "features": proc[1], "actions": proc[2]},
            "n": st["n"], "gain": st["mean_diff"], "ci95": st["ci95"],
            "mde80": st["mde80"], "second_order_contribution": st["mean_diff"],
            "retention": st_ret["mean_diff"], "unfamiliar": st_unf["mean_diff"],
            "cost_units": cost_units, "gain_per_1000": gain_per_1k,
            "status": status, "reasons": reasons,
        })
        with open(OUT / "recovery_rows.jsonl", "a") as fh:
            fh.write(json.dumps(rows[-1]) + "\n")
        print(f"slot {slot} {block} {status} gain={st['mean_diff']:+.4f} "
              f"ci={st['ci95'][0]:+.4f}..{st['ci95'][1]:+.4f} "
              f"ret={st_ret['mean_diff']:+.4f} unf={st_unf['mean_diff']:+.4f}", flush=True)
    recovered = [r for r in rows if r["status"] == "RECOVERED_EARNED"]
    summary = {
        "schema": "cain42.ksr70.recovery.v1",
        "status_line": STATUS,
        "seed": SEED,
        "slots_attempted": len(rows),
        "recovered_earned": len(recovered),
        "recovered_slots": [r["slot"] for r in recovered],
        "still_failed": sum(1 for r in rows if r["status"] == "STILL_FAILED"),
        "partial": sum(1 for r in rows if r["status"] == "PARTIAL"),
        "decline_upheld": sum(1 for r in rows if r["status"] == "DECLINE_UPHELD"),
        "total_cost_units": sum(r["cost_units"] for r in rows),
        "total_gross_gain": sum(r["gain"] for r in recovered),
        "gross_gain_per_1k": (sum(r["gain"] for r in recovered) /
                              max(1, sum(r["cost_units"] for r in rows)) * 1000),
        "wall_clock_s": round(time.time() - t0, 2),
        "rows": rows,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "recovery_summary.json").write_text(json.dumps(summary, indent=1))
    (OUT / "recovery_registry.json").write_text(json.dumps({
        "schema": "cain42.ksr70.recovery_registry.v1",
        "status_line": STATUS,
        "by_slot": rows,
        "summary": {k: summary[k] for k in
                    ("slots_attempted", "recovered_earned", "still_failed", "partial",
                     "decline_upheld", "total_cost_units", "total_gross_gain")},
    }, indent=1))
    with open(OUT / "recovery_rows.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(json.dumps({k: summary[k] for k in
                      ("slots_attempted", "recovered_earned", "recovered_slots",
                       "still_failed", "partial", "decline_upheld",
                       "total_cost_units", "wall_clock_s")}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
