#!/usr/bin/env python3
"""Independent verifier for the finalized 24-seed KSR-65 package.

It re-derives the arm means, primary and secondary contrasts, per-rung deltas
and factorial effects from the stored raw rows with SciPy, verifies the manifest
and preregistration commitment, and deterministically replays two final chain
policies on the regenerated confirmatory streams.

It does not import the KSR-65 discovery loop.  The replay necessarily uses the
frozen world/evaluator implementation; that is a reproducibility check, not an
external reproduction.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "ksr65"))

import core  # noqa: E402
import run as runner  # noqa: E402

OUT = ROOT / "artifacts" / "ksr65"
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
SESOI = 0.05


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


def pt(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    d = a - b
    n = len(d)
    mean = float(d.mean())
    sd = float(d.std(ddof=1)) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else float("inf")
    if n > 1 and se > 0:
        t, p = stats.ttest_rel(a, b)
        tc = float(stats.t.ppf(0.975, n - 1))
        t80 = float(stats.t.ppf(0.80, n - 1))
        ci = [mean - tc * se, mean + tc * se]
        mde = (tc + t80) * se
    else:
        t, p, ci, mde = 0.0, 1.0, [mean, mean], 0.0
    return {"n": n, "mean": mean, "sd": sd, "se": se, "t": float(t), "p": float(p), "ci95": ci, "mde80": mde}


def main():
    checks = []

    def check(name, ok, detail):
        checks.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)

    man = load("KSR65_MANIFEST.json")
    bad = [n for n, h in man["files"].items() if not (OUT / n).exists() or sha(OUT / n) != h]
    root = merkle(list(man["files"].values()))
    check("manifest_hashes", not bad, f"{len(man['files'])} files; bad={bad}")
    check("merkle_root", root == man["merkle_root"], f"{root[:16]}... vs {man['merkle_root'][:16]}...")

    prereg = load("KSR65_PREREGISTRATION.json")
    commit = load("SALTS_COMMITMENT.json")
    salted = load("salts.json")
    ph = sha(OUT / "KSR65_PREREGISTRATION.json")
    check("preregistration_hash", ph == commit["prereg_sha256"], f"{ph[:16]}...")
    defect = prereg.get("frozen_at_utc", "") > "2026-12-05T12:06:00Z"
    check("preregistration_timestamp_defect_recorded", defect, f"frozen_at_utc={prereg.get('frozen_at_utc')} (later than run start; recorded in deviations)")

    cm = load("KSR65_CROSS_MECHANISM_RESULTS.json")
    sv = load("KSR65_STATISTICAL_VALIDATION.json")
    scores = cm["arm_scores"]

    # arm means
    mean_ok = True
    badm = []
    for suite, arms in scores.items():
        for arm, vals in arms.items():
            ref = cm["arm_means"][f"{suite}:{arm}"]
            if abs(float(np.mean(vals)) - ref) > 1e-6:
                mean_ok = False
                badm.append(f"{suite}:{arm}")
    check("arm_means", mean_ok, f"{sum(len(v) for v in scores.values())} arm/suite means; bad={badm}")

    # primary
    prim = pt(scores["C2"]["CHAIN"], scores["C2"]["FIXED_COMBINATION"])
    p_ok = abs(prim["mean"] - sv["primary"]["mean_diff"]) < 1e-6 and abs(prim["ci95"][0] - sv["primary"]["ci95"][0]) < 1e-4
    check("primary_contrast", p_ok, f"re-derived {prim['mean']:+.6f} CI {prim['ci95'][0]:+.6f}..{prim['ci95'][1]:+.6f}")

    # secondary
    sec_ok = True
    bads = []
    for suite, contrasts in sv["secondary"].items():
        for arm, ref in contrasts.items():
            if arm == "ORACLE_minus_CHAIN":
                c = pt(scores[suite]["ORACLE"], scores[suite]["CHAIN"])
            else:
                c = pt(scores[suite]["CHAIN"], scores[suite][arm])
            if abs(c["mean"] - ref["mean_diff"]) > 1e-6 or abs(c["p"] - ref["p"]) > 1e-5:
                sec_ok = False
                bads.append(f"{suite}:{arm}")
    check("secondary_contrasts", sec_ok, f"{sum(len(v) for v in sv['secondary'].values())} contrasts; bad={bads}")

    # per-rung
    pr = load("KSR65_PER_RUNG_CONTRIBUTIONS.json")
    raw = load("KSR65_RAW.json")
    pr_ok = True
    badp = []
    for suite, rows in raw["rows"].items():
        curves = [r["per_gen_scores"] for r in rows]
        for g in range(1, len(curves[0])):
            c = pt([x[g] for x in curves], [x[g - 1] for x in curves])
            ref = pr["suites"][suite]["deltas"][g - 1]
            if abs(c["mean"] - ref["contribution"]) > 1e-6:
                pr_ok = False
                badp.append(f"{suite}:G{g+1}")
    check("per_rung_deltas", pr_ok, f"all suite generations; bad={badp}")

    # factorial
    fa = load("KSR65_FACTORIAL_ABLATIONS.json")
    f_ok = True
    badf = []
    for suite, cells in fa["cells"].items():
        keys = sorted(cells)
        def vec(k):
            return np.asarray([cells[s][k] for s in keys], float)
        def eff(term):
            out = np.zeros(len(keys))
            for key in cells[keys[0]]:
                bits = [int(key[1]), int(key[3]), int(key[5])]
                idx = {"A": 0, "B": 1, "C": 2}
                sign = 1
                for t in term:
                    sign *= 1 if bits[idx[t]] else -1
                out += sign / 4.0 * vec(key)
            return out
        for term, name in (("AB", "interaction_AB"), ("AC", "interaction_AC"), ("BC", "interaction_BC"), ("ABC", "interaction_ABC")):
            v = eff(term)
            ref = fa["effects"][suite][name]["mean"]
            if abs(float(v.mean()) - ref) > 1e-9:
                f_ok = False
                badf.append(f"{suite}:{name}")
    check("factorial_effects", f_ok, f"re-derived 2x2x2; bad={badf}")

    # deterministic replay of CHAIN for seed 0 in each suite
    salts = {"C1": salted["c1_salt"], "C2": salted["c2_salt"]}
    variants = {"C1": 1, "C2": 2}
    nregs = {"C1": 4, "C2": 5}
    replay_ok = True
    replay_detail = []
    for suite in ("C1", "C2"):
        row = raw["rows"][suite][0]
        idx = int(row["selection"]["chosen_generation"]) - 1
        rec = row["chain_hist"][idx]["policy"]
        p = core.Policy(
            actions=tuple(rec["actions"]), blocks=tuple(rec["blocks"]), router=rec["router"],
            fixed_block=rec["fixed_block"], transition_p=float(rec["transition_p"]),
            use_change=bool(rec["use_change"]), change_threshold=float(rec["change_threshold"]),
            online_table=bool(rec["online_table"]), discovered=tuple(row["chain_final"].get("discovered", [])),
        )
        seed = row["seed"]; variant = variants[suite]; n_reg = nregs[suite]
        got = runner.eval_on(
            p,
            core.make_stream(f"ksr65-{seed}-{variant}-conf-fit", runner.FIT_MISSIONS, variant, n_reg=n_reg, salt=f"{salts[suite]}|conf"),
            core.make_stream(f"ksr65-{seed}-{variant}-conf-test", runner.TEST_MISSIONS, variant, n_reg=n_reg, salt=f"{salts[suite]}|conf"),
            n_reg,
            12000 + seed,
        )["score"]
        ref = row["arms"]["CHAIN"]["score"]
        ok = abs(got - ref) < 1e-9
        replay_ok = replay_ok and ok
        replay_detail.append(f"{suite} seed{seed}: {got:.6f} vs {ref:.6f}")
    check("deterministic_policy_replay", replay_ok, "; ".join(replay_detail))

    # gate consistency
    gates = load("KSR65_BREAKTHROUGH_GATES.json")["gates"]
    c1 = pt(scores["C1"]["CHAIN"], scores["C1"]["FIXED_COMBINATION"])
    g8_ok = (
        prim["mean"] >= 0.05 and prim["ci95"][0] > 0 and prim["mde80"] <= 0.05 and c1["mean"] >= -0.01
    )
    check("gate_G8_consistency", (gates["G8"]["status"] == "PASS") == g8_ok, f"G8={gates['G8']['status']}, recomputed_pass={g8_ok}")
    pos_inter = [
        k for k in ("interaction_AB", "interaction_AC", "interaction_BC", "interaction_ABC")
        if fa["effects"]["C2"][k]["mean"] > 0 and fa["effects"]["C2"][k]["ci95"][0] > 0 and fa["effects"]["C2"][k]["mde80"] <= 0.05
    ]
    check("gate_G5_consistency", (gates["G5"]["status"] == "PASS") == bool(pos_inter), f"G5={gates['G5']['status']}, positive={pos_inter}")

    overall = "PASS" if all(c["status"] == "PASS" for c in checks) else "FAIL"
    doc = {
        "schema": "cain42.ksr65.independent_audit.v1",
        "status_line": STATUS,
        "overall": overall,
        "checks": checks,
        "primary_rederived": prim,
        "C1_rederived": c1,
        "external_reproductions": 0,
        "scope": "internal independent re-derivation, generator replay and policy replay; not an external lab",
        "preregistration_timestamp_defect": defect,
        "note": "A PASS here does not satisfy external independent reproduction (G11).",
    }
    (OUT / "KSR65_INDEPENDENT_AUDIT.json").write_text(json.dumps(doc, indent=1))
    print(json.dumps({"overall": overall, "checks": {c["check"]: c["status"] for c in checks}}, indent=1))
    sys.exit(0 if overall == "PASS" else 1)


if __name__ == "__main__":
    main()
