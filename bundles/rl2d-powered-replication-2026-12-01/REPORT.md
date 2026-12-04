# RL2D-P — powered replication of the joint primitive-scoring discovery

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

The authoritative RL-2D result was UNDERPOWERED at n=96 (mean +0.0833, MDE 0.2019 >
SESOI 0.15, required n 174). This campaign reruns the same estimator on fresh committed
salts, three families (the original and two held-out), n=192 worlds per family per salt,
and identical 32 sampled rows per arm. 0 model calls.

**Verdict:** `PARTIAL`.

## Decisions by family

- **F1**: CONFIRMED (joint−none +0.8099, MDE 0.0562, n 384)
- **F2**: CONFIRMED (joint−none +0.9922, MDE 0.0126, n 384)
- **F3**: CONFIRMED (joint−none +0.3958, MDE 0.0700, n 384)

## Hypotheses

- **H1_original_confirmed** — SUPPORTED: F1 joint-vs-none is CONFIRMED at n>=174 on fresh salts ({'mde': 0.036553, 'mean': 0.732639, 'n': 1152})
- **H2_joint_beats_score_one** — SUPPORTED: joint scoring solves more than the score-one baseline (0.40191)
- **H3_joint_matches_oracle** — NOT SUPPORTED: joint matches the oracle within 0.05 on F1 ({'joint': 0.809896, 'none': 0.0, 'old': 0.106771})
- **H4_held_out_families** — SUPPORTED: the joint advantage holds on held-out F2 and F3 ({'F2': {'mde': 0.012606, 'mean': 0.992188, 'n': 384, 'required_n': 3}, 'F3': {'mde': 0.070017, 'mean': 0.395833, 'n': 384, 'required_n': 84}})
- **H5_power** — SUPPORTED: every family is decision-grade at n=192 (MDE < SESOI) ({'F1': 0.05618, 'F2': 0.012606, 'F3': 0.070017})
- **H6_matched_budget** — SUPPORTED: all arms use the same 32 sampled rows; joint prunes candidates, adds no samples ({'arms_share_rows': True, 'sample_rows': 32})

## Finding

At n=192 on fresh salts the joint primitive-scoring advantage is **decision-grade**:
F1 joint−none **+0.8099** with MDE **0.0562**
(the original pilot was UNDERPOWERED at n=96). It transfers to two held-out families.
It does **not** match the oracle on F1 (0.810 vs 1.000), so joint scoring is a real
improvement over score-one, not a complete primitive-identification method. H3 is
published as NOT SUPPORTED.
