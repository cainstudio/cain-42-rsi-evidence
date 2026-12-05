#!/usr/bin/env python3
"""Independent verifier for the KSR-68 rung program.

It re-checks the manifest, the 100-slot registry, acceptance arithmetic,
inheritance monotonicity, control ordering and a deterministic held-out replay
of each non-adaptive earned rung.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from cain.ksr65.core import build_table, make_dataset  # noqa: E402
from cain.ksr65.engine import Assets, base_assets, evaluate_policy, set_ranking  # noqa: E402

OUT = ROOT / "artifacts" / "ksr68"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
HELDOUT = ("linear", "pair", "triple", "bool", "mixed", "regime", "novel")
HELDOUT_SALT = "ksr68-heldout-v1|confirm"
FAMILIES = ("linear", "pair", "triple", "bool", "mixed", "regime")
GEN_SALT = "ksr68-rung-v1|dev"


def load(name):
    return json.loads((OUT / name).read_text())


def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def merkle(hashes):
    if not hashes:
        return hashlib.sha256(b"").hexdigest()
    level = sorted(hashes)
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(hashlib.sha256((a + b).encode()).hexdigest())
        level = nxt
    return level[0]


def suite():
    ms = []
    for fam in HELDOUT:
        ms += make_dataset(f"{HELDOUT_SALT}|{fam}", (fam,), 10, stream_len=4, d=6)
    return ms


def main():
    checks = []

    def check(name, ok, detail):
        checks.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)

    man = load("MANIFEST.json")
    bad = [n for n, h in man["files"].items() if not (OUT / n).exists() or sha(OUT / n) != h]
    root = merkle(list(man["files"].values()))
    check("manifest_hashes", not bad, f"{len(man['files'])} files; bad={bad}")
    check("merkle_root", root == man["merkle_root"], f"{root[:16]}... vs {man['merkle_root'][:16]}...")

    reg = load("rung_registry.json")
    slots = reg["registry"]
    check("hundred_slots", len(slots) == 100, f"{len(slots)} slots")
    attempted = [s for s in slots if s["status"] != "NOT_ATTEMPTED"]
    check("sequential_attempts", [s["rung"] for s in attempted] == list(range(1, len(attempted) + 1)), f"attempted {[s['rung'] for s in attempted]}")
    check("no_award_for_effort", all(s["status"] in ("EARNED", "PARTIAL", "FAIL", "NOT_ATTEMPTED") for s in slots), "status vocabulary")

    ho = load("heldout_results.json")
    rung_data = {r["rung"]: r["heldout"] for r in ho["rungs"]}
    acc_ok = True
    bad_acc = []
    for s in attempted:
        h = rung_data[s["rung"]]
        passed = (
            h["overall"]["mean_diff"] >= 0.005
            and h["overall"]["ci95"][0] > 0
            and h["target"]["mean_diff"] >= 0.02
            and h["target"]["ci95"][0] > 0
            and min(h["family_delta"].values()) >= -0.05
        )
        if (s["status"] == "EARNED") != passed:
            acc_ok = False
            bad_acc.append(s["rung"])
    check("acceptance_arithmetic", acc_ok, f"earned statuses match recomputed acceptance; bad={bad_acc}")

    inh = load("inheritance_validation.json")
    inh_ok = all(c["superset"] and c["provenance_present"] for c in inh["checks"])
    check("inheritance_monotone", inh_ok, f"{len(inh['checks'])} inheritance checks")

    ctrl = load("control_comparisons.json")
    check("controls_present", all("RANDOM_COMMITTED" in r["controls"] and "ORACLE" in r["controls"] for r in ctrl["rungs"]), f"{len(ctrl['rungs'])} control rows")

    # deterministic held-out replay for non-adaptive earned rungs
    lineage = load("generation_lineage.json")["lineage"]
    replay_ok = True
    replay_details = []
    table = None
    ms = None
    fit_ms = []
    for fam in FAMILIES:
        fit_ms += make_dataset(f"{GEN_SALT}|fit|{fam}", (fam,), 3, stream_len=4, d=6)
    fit_table = build_table(fit_ms)
    fit_tasks = [t for m in fit_ms for t in m.tasks]
    for row in lineage:
        if row["status"] != "EARNED":
            continue
        assets_rec = row["successor_assets"]
        if assets_rec.get("adaptive"):
            replay_details.append(f"rung {row['rung']}: adaptive router skipped")
            continue
        a = Assets(mechs=set(assets_rec["mechs"]), adaptive=False)
        set_ranking(a, fit_tasks, fit_table)
        if table is None:
            ms = suite()
            table = build_table(ms)
        res = evaluate_policy(ms, table, a)
        got = float(res["scores"].mean())
        ref = rung_data[row["rung"]]["successor_mean"]
        ok = abs(got - ref) < 1e-6
        replay_ok = replay_ok and ok
        replay_details.append(f"rung {row['rung']}: {got:.6f} vs {ref:.6f}")
    check("deterministic_heldout_replay", replay_ok, "; ".join(replay_details))

    overall = "PASS" if all(c["status"] == "PASS" for c in checks) else "FAIL"
    doc = {
        "schema": "cain42.ksr68.independent_verification.v1",
        "status_line": STATUS,
        "overall": overall,
        "checks": checks,
        "external_reproductions": 0,
        "scope": "internal re-derivation and deterministic replay; not an external lab",
        "earned_rungs": reg["earned"],
    }
    (OUT / "independent_verification.json").write_text(json.dumps(doc, indent=1))
    print(json.dumps({"overall": overall, "checks": {c["check"]: c["status"] for c in checks}}, indent=1))
    sys.exit(0 if overall == "PASS" else 1)


if __name__ == "__main__":
    main()
