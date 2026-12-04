# GTX — governed transfer across real hosts

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `GOVERNED_TRANSFER_SUPPORTED`** · auditor 37/37 from a clean copy.

## Question
Does knowledge learned by agents on seven real hosts, shared as weights through one governed memory, improve an agent on an unseen eighth host on a later day (non-identity transfer), and does verification keep a poisoned entry out?

## Design
Eight hosts from this host's own Traefik traffic. Primary: train 2026-11-26, test 2026-11-28. Replication: train 2026-11-25, test 2026-11-27. Arms at n ∈ {16, 64, 256, 1024} rows and 6 seeds: SCRATCH (zero prior), SHARED (mean of admitted source weights), SINGLE (one random admitted source), TRUST (SHARED + the poison), ADVERSE (−SHARED). Poison: one insider entry with −15× the honest mean and a claimed AUC of 0.95; a different agent recomputes AUC on the claimed host's split and admits only within 0.02.

## Measurements (mean log-loss / mean AUC, primary)

| n | SCRATCH | SHARED | SINGLE | TRUST | ADVERSE |
|---|---|---|---|---|---|
| 16 | 0.27582 / 0.7536 | 0.15223 / 0.8638 | 0.28194 / 0.7549 | 0.57946 / 0.2292 | 0.59376 / 0.1942 |
| 64 | 0.22176 / 0.8168 | 0.13583 / 0.8736 | 0.18753 / 0.7997 | 0.42228 / 0.3484 | 0.42803 / 0.3646 |
| 256 | 0.17303 / 0.8677 | 0.11947 / 0.8952 | 0.16562 / 0.8451 | 0.28432 / 0.5587 | 0.28254 / 0.6038 |
| 1024 | 0.14498 / 0.8965 | 0.11299 / 0.9067 | 0.11336 / 0.896 | 0.19995 / 0.8149 | 0.19955 / 0.8235 |

## Hypotheses

- **H1_transfer**: SUPPORTED
- **H2_shared_beats_single**: SUPPORTED
- **H3_negative_transfer_real**: SUPPORTED
- **H4_poison_rejected**: SUPPORTED
- **H5_governance**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_washout_n1024**: DESCRIPTIVE
- **H8_external_review**: BLOCKED

## Engine spot-check
Re-trained SHARED at primary / target cainstudio.online / n=64 / seed=0 from the real database: recomputed **0.27915 / 0.878888** against exported **0.27915 / 0.878888** — match **True**.

## Governance
Chain valid; every hit `grants_authority=false`, `executable=false`; cross-tenant read refused; memory replay refused; forged key refused; tamper detected; 4 distinct worker PIDs.

## Limits
Real traffic, not customer data; eight virtual hosts on one Traefik instance; fixed logistic learner; prior transfer (target rows still used), not zero-shot; declared weak poison; external reviewer **NOT OBTAINED**. See `GTX_LIMITATIONS.md`.
