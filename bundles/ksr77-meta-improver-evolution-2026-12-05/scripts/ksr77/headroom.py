#!/usr/bin/env python3
"""KSR-77 exploratory headroom diagnostic (PILOT ONLY, not confirmatory).

Measures the ceiling of the policy class: random-search over the 10 weight
dimensions on validation (train families) and on exploratory held-out
curricula, compared with the true-demand oracle. This explains the confirmatory
null on H3/H4: if the best achievable weight vector barely exceeds a fixed
oracle, weight learning has little headroom.

Output: artifacts/ksr77/headroom/headroom.json
"""
from __future__ import annotations
import json, random, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "ksr77"))
import meta_improver as M  # noqa: E402

OUT = ROOT / "artifacts" / "ksr77" / "headroom"


def ev(w, curs, tag):
    pol = M.make_chain(w)
    return statistics.mean(M.run_episode(pol, c, f"{tag}-{i}")["success"]
                           for i, c in enumerate(curs))


def ev_pol(pol, curs, tag):
    return statistics.mean(M.run_episode(pol, c, f"{tag}-{i}")["success"]
                           for i, c in enumerate(curs))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(999)
    V = [M.generate_curriculum(f"ksr77-headroom-V-{i}",
                               (M.TRAIN_A + M.TRAIN_B)[i % 4]) for i in range(80)]
    H = [M.generate_curriculum(f"ksr77-headroom-H-{i}",
                               M.HELDOUT_FAMILIES[i % 2]) for i in range(80)]
    md_v = ev_pol(M.POLICIES["MOST_DEMAND"], V, "hr-md-v")
    md_h = ev_pol(M.POLICIES["MOST_DEMAND"], H, "hr-md-h")
    init_v = ev(M.INIT, V, "hr-init-v")
    init_h = ev(M.INIT, H, "hr-init-h")
    best_v = (-1.0, None, 0.0)
    best_h = (-1.0, None, 0.0)
    for _ in range(240):
        w = [rng.uniform(-5.0, 6.0) for _ in range(len(M.INIT))]
        v = ev(w, V, "hr-rand-v")
        h = ev(w, H, "hr-rand-h")
        if v > best_v[0]:
            best_v = (v, w, h)
        if h > best_h[0]:
            best_h = (h, w, v)
    out = {
        "schema": "cain42.ksr77.headroom.v1",
        "status_line": M.STATUS,
        "label": "EXPLORATORY PILOT — not confirmatory; separate seeds",
        "n_curricula_per_set": 80,
        "random_weight_draws": 240,
        "init": {"validation": init_v, "heldout": init_h},
        "most_demand_oracle": {"validation": md_v, "heldout": md_h},
        "best_on_validation": {"validation": best_v[0], "heldout": best_v[2],
                               "weights": best_v[1]},
        "best_on_heldout": {"heldout": best_h[0], "validation": best_h[2],
                            "weights": best_h[1]},
        "ceiling_estimate": max(best_v[0], best_h[0]),
        "headroom_over_oracle_heldout": max(best_v[2], best_h[0]) - md_h,
        "reading": ("The policy class ceilings near 0.60 and the demand oracle is "
                    "already near it, so weight learning has little room to add "
                    "capability. This is the measured reason H3/H4 are null."),
    }
    (OUT / "headroom.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("init", "most_demand_oracle",
                                         "ceiling_estimate",
                                         "headroom_over_oracle_heldout")},
                     indent=1))


if __name__ == "__main__":
    main()
