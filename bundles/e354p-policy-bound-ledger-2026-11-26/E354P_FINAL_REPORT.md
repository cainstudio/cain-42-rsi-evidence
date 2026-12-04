# E354-P — Final report: Policy-Bound Lift Ledger and Policy-Admin Separation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: POLICY_BOUND_LEDGER.** E353-P left two limits: the lift recorded the policy hash but the ledger chain did not include it, and the same two approvers who lift could also set the budget. E354-P closes both: a **separate policy-admin signature** (a third role) is required for the policy, and every new lift ledger entry **binds the policy hash** in a v2 entry hash. Old v1 entries remain verifiable with their original formula.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 2 worlds) | **8** |
| PARITY | **8/8** |
| admin-signed policy: first three / fourth / hash | **8/8 · 8/8 · 8/8** |
| policy without the admin refused | **8/8** `POLICY_INVALID` |
| policy with only the admin refused | **8/8** `POLICY_INVALID` |
| policy edited after signing refused | **8/8** `POLICY_INVALID` |
| two policies: both lifts / distinct hashes | **8/8 · 8/8** |
| ledger v2 (policy-bound) / v1 entries | **40 / 8** |
| ledger chain | **True** |
| no policy: default lift accepted | **8/8** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| hypothesis | verdict |
|---|---|
| H1_admin_signed_policy_enforces | **SUPPORTED** |
| H2_no_admin_refused | **SUPPORTED** |
| H3_admin_only_refused | **SUPPORTED** |
| H4_tampered_refused | **SUPPORTED** |
| H5_ledger_binds_policy_hash | **SUPPORTED** |
| H6_two_policies_bound | **SUPPORTED** |
| H7_no_policy_v1 | **SUPPORTED** |
| H8_parity | **SUPPORTED** |
| H9_external_review | **BLOCKED** |

## What the run shows

1. **The budget setter is a different role.** A policy without the policy admin was refused `POLICY_INVALID` in **8/8**; a policy signed only by the admin was refused in **8/8**. The two lift approvers cannot set the budget alone.
2. **The budget is still enforced.** The three-signature policy accepted three lifts and refused the fourth `LIFT_QUOTA_EXHAUSTED` in **8/8**, with a policy hash on the accepted lifts in **8/8**.
3. **The ledger binds the policy.** **40** v2 entries (policy-bound) and **8** v1 entries (no policy) form one valid chain (**True**). Two lifts under two different policies carried two distinct hashes in **8/8**, each binding its own policy.
4. **Backward compatible.** Without a policy, one lift was accepted in 8/8 and its v1 entry chained under the original formula.

## The policy contract

The policy statement is `{schema, lifts_per_epoch, lifetime_cap, window_cap, window_s, max_window_s, min_approvers, approvers, policy_admin, issued_at, not_after}`. It requires signatures from two distinct lift approvers **and** a distinct policy admin; the admin may not be one of the approvers. A lift ledger entry with a policy hash uses the v2 formula `sha256('v2|' + base + '|' + policy_hash)`; an entry without one keeps the v1 formula.

## Replication

The second salt repeats the direction: PARITY **4/4**, fourth refused **4/4**, no admin **4/4**, admin only **4/4**, tampered **4/4**, chainbind **4/4**, no policy **4/4**. Replication verdict: **NOT_SUPPORTED**.

## What this does not show

- Constructed exact-length DNF worlds; E306/E334 and production paths are pinned by SHA-256.
- Two OS processes on one host share SQLite; not multi-host or a network boundary.
- The three keys (two approvers + policy admin) are study-generated Ed25519 keys; real identity/KMS is not solved.
- The policy admin separates roles in code; it does not stop a human who controls all three keys.
- The v2 entry formula binds policy_hash for new entries; the v1 formula is preserved for entries without a policy.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, the shared-key and three public keys, all 8 cells, the six policy fixtures, the global ledger, the chains, the manifest and the standalone verifier. The verifier re-verifies every policy signature, recomputes the summary/verdict and rebuilds the v1/v2 ledger chain; it imports no CAIN code.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
