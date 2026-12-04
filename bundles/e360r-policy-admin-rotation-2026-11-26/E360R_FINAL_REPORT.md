# E360-R — Final report: Two-Person Policy-Admin Rotation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: POLICY_ADMIN_ROTATED.** A policy admin key cannot be forever. E360-R pins a root admin and rotates it with a statement signed by **both** the outgoing and the incoming key. After rotation the old admin's policies are refused; a retired key loses budget authority.

| quantity | result |
|---|---|
| baseline (root carol, no chain) | **accepted** |
| old-admin policy after carol→dave | **POLICY_ADMIN_ROTATED** |
| new-admin policy after the rotation | **accepted** |
| one-signature rotation | **POLICY_ROTATION_INVALID BAD_SIGNATURE dave** |
| wrong-signer rotation | **POLICY_ROTATION_INVALID BAD_SIGNATURE dave** |
| broken chain | **POLICY_ROTATION_INVALID BROKEN_CHAIN** |
| replay of the same link | **POLICY_ROTATION_INVALID BROKEN_CHAIN** |
| ledger | **2 policy-bound v2 entries**, chain valid |
| model calls | **0** |

## Hypotheses

| hypothesis | verdict |
|---|---|
| H1_baseline_accepted | **SUPPORTED** |
| H2_old_admin_refused | **SUPPORTED** |
| H3_new_admin_accepted | **SUPPORTED** |
| H4_bad_rotations_refused | **SUPPORTED** |
| H5_replay_refused | **SUPPORTED** |
| H6_external_review | **BLOCKED** |

## What the run shows

1. **The root admin works** with no rotation chain.
2. **Rotation works:** after carol→dave, a policy signed by carol is refused `POLICY_ADMIN_ROTATED` and a policy signed by dave is accepted.
3. **Forgery fails closed:** one signature, the wrong incoming signer, a broken chain and a replayed link are all refused `POLICY_ROTATION_INVALID`.
4. **The ledger stays policy-bound** with two v2 entries in a valid chain.

## What this proves

The budget setter is replaceable by a two-person signed rotation, and a retired key cannot set the budget. This is the key-lifecycle half of the separation of duties.

## What this does not show

- Constructed policy/rotation fixtures; no constructed-world pipeline.
- The rotation chain is a local JSON file; a real deployment needs a protected/anchored store.
- Keys are study-generated Ed25519 keys; real identity/KMS is not solved.
- The root admin is pinned by an environment variable; protecting that pin is operator work.
- No live PBFT anchor in this study (E357-A/E358-C cover anchoring).
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

The bundle carries the preregistration and freeze, the five public keys, both policies, the five rotation fixtures, the ledger, the manifest and the standalone verifier.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
