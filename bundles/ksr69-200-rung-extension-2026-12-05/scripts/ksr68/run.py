#!/usr/bin/env python3
"""KSR-68 runner: strict rung-by-rung compounding.

Baseline: the best validated generation from KSR-65 (selected from the raw
KSR-65 evidence, no new tuning). Rungs 2..N are attempted on fresh families
with fresh salts. A rung is earned only under the KSR68 rung.acceptance rules.

    python3 scripts/ksr68/run.py --pilot
    python3 scripts/ksr68/run.py --final
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "ksr65"))
sys.path.insert(0, str(ROOT / "scripts" / "ksr68"))
import core
from core import Policy, OPS, LEARNED, BLOCKS
import rung as R
from cain.decidability.stats import paired

OUT = ROOT / "artifacts" / "ksr68_strict"
SESOI = 0.05
FAMILIES = [2, 3, 4, 1]
ARMS = ("META", "STATIC", "RANDOM", "NO_GUARD", "NO_COST")
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def spec(p: Policy):
    return {"actions": list(p.actions), "blocks": list(p.blocks), "router": p.router,
            "fixed_block": p.fixed_block, "p": p.transition_p, "change": p.use_change,
            "change_threshold": p.change_threshold, "online": p.online_table,
            "discovered": list(p.discovered)}


def clean(rec):
    out = {k: v for k, v in rec.items() if k not in ("parent", "candidate", "rows")}
    out["parent"] = spec(rec["parent"])
    out["candidate"] = spec(rec["candidate"]) if rec["candidate"] else None
    out["rows"] = [{k: v for k, v in row.items() if k != "policy"} for row in rec.get("rows", [])]
    return out


def fixed_policy():
    return Policy(actions=tuple(OPS + LEARNED), blocks=tuple(BLOCKS), router="ensemble",
                  fixed_block="linear", transition_p=0.93, online_table=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--final", action="store_true")
    args = ap.parse_args()
    seeds = [0, 1] if args.pilot else list(range(8))
    rungs = 2 if args.pilot else 4
    families = FAMILIES[:rungs]
    t0 = time.time()
    salts = json.loads((OUT / "salts.json").read_text())
    campaign_salt = salts["campaign_salt"]
    all_rows = {}
    for arm in ARMS:
        rows = []
        for seed in seeds:
            recs, final = R.run_lineage(seed, families, arm, campaign_salt)
            salt = f"{campaign_salt}|{seed}|portfolio|conf"
            pf = R.portfolio_score(final, seed, salt)
            rows.append({"seed": seed, "arm": arm, "rungs": [clean(r) for r in recs],
                         "earned": sum(1 for r in recs if r["earned"]),
                         "final_portfolio": pf,
                         "final_mean": statistics.mean(pf.values()),
                         "final_policy": spec(final),
                         "total_cost_units": sum(r["cost_units"] for r in recs),
                         "gain_per_1k": (sum(r["fresh_gain"] for r in recs if r["earned"]) /
                                         max(1, sum(r["cost_units"] for r in recs)) * 1000),
                         "negative_transfer_events": sum(1 for r in recs
                                                         if r["retention_loss_fresh"] > R.MIN_RETENTION)})
            print(f"{arm} seed {seed} earned {rows[-1]['earned']} final {rows[-1]['final_mean']:.4f}", flush=True)
        all_rows[arm] = rows
    # fixed and oracle on the same fresh portfolio salt
    fixed_scores, oracle_scores = {}, {}
    for seed in seeds:
        salt = f"{campaign_salt}|{seed}|portfolio|conf"
        fixed_scores[seed] = R.portfolio_score(fixed_policy(), seed, salt)
        oracle_scores[seed] = {f: R.oracle_family(f, seed, salt) for f in (1, 2, 3, 4)}
    doc = {"schema": "cain42.ksr68.raw.v1", "status_line": STATUS_LINE,
           "pilot": args.pilot, "seeds": seeds, "rungs": rungs, "families": families,
           "arms": all_rows, "fixed_portfolio": fixed_scores, "oracle_portfolio": oracle_scores,
           "wall_s": round(time.time() - t0, 1), "model_calls": 0}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "KSR68_RAW.json").write_text(json.dumps(doc, indent=1))
    print("wrote", OUT / "KSR68_RAW.json", "wall", doc["wall_s"])


if __name__ == "__main__":
    main()
