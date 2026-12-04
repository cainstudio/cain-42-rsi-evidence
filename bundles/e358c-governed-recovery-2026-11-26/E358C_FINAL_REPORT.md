# E358-C — Final report: The Full Governed-Recovery Contract in One Sequence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: GOVERNED_RECOVERY_END_TO_END.** Each gate was proven separately. E358-C exercises them in one live run: a policy signed by two approvers and a separate policy admin, per-epoch and lifetime quotas, a v2 policy-bound ledger, and a live PBFT anchor-before-accept. Every refusal path fails closed.

| quantity | result |
|---|---|
| cluster | **cain-mr-03 · 3 of 4** |
| L1 / L2 / B1 anchor sequences | **[805286, 805297, 805306]** |
| receipts offline | **3/3 NOTARIZED** |
| second lift same epoch | **LIFT_BUDGET_EXHAUSTED** |
| third lifetime lift | **LIFT_QUOTA_EXHAUSTED** |
| no-admin policy | **POLICY_INVALID carol** |
| unreachable anchor | **ANCHOR_FAILED URLError** · **0** rows |
| tampered receipt | **NOT_VERIFIED** |
| ledger | **3 policy-bound anchored entries**, chain valid |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| hypothesis | verdict |
|---|---|
| H1_policy_admin_and_anchor | **SUPPORTED** |
| H2_lifetime_quota | **SUPPORTED** |
| H3_per_epoch_budget | **SUPPORTED** |
| H4_no_admin_refused | **SUPPORTED** |
| H5_anchor_down_fails_closed | **SUPPORTED** |
| H6_receipts_and_tamper | **SUPPORTED** |
| H7_policy_bound_chain | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **Policy + admin + anchor.** L1 was accepted with a policy hash and anchor sequence **805286**; L2 at **805297**; B1 at **805306**. All three receipts verify **offline**.
2. **Quotas hold.** A second lift in the same epoch was refused **LIFT_BUDGET_EXHAUSTED**; the third lifetime lift was refused **LIFT_QUOTA_EXHAUSTED**.
3. **The admin role is required.** A policy without carol was refused **POLICY_INVALID carol**.
4. **No fabric, no lift.** An unreachable anchor returned **ANCHOR_FAILED URLError** and wrote **0** rows.
5. **A tampered receipt is rejected** and the ledger has three policy-bound anchored entries in a valid chain.

## What this proves

The recovery contract holds as a single sequence: the policy and the admin gate the budget, the quotas gate per-epoch and lifetime use, the ledger binds the policy, and the live Byzantine quorum gates acceptance. Remove any gate and the run fails closed.

## What this does not show

- Live study: the QaaS cluster was reachable at run time; the receipts are verifiable offline.
- The cluster is cain-mr-03, operational but quarantined for customer anchoring; a study anchor, not a customer anchor or a safety claim.
- The policy/keys are study-generated; real identity/KMS is not solved.
- The per-lift anchor adds live latency; no SLA is claimed.
- The production gate trusts the QaaS response; the study re-verifies every receipt offline.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

The bundle carries the preregistration and freeze, the three live receipts, the ledger, all refusal results, the published QaaS and PBFT certificate verifiers, the manifest and the standalone verifier.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
