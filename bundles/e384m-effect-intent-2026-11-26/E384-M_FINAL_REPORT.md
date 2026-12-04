# E384-M — Final report: Effect–Intent Reconciliation in One Governed Shared Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: EFFECT_INTENT_RECONCILIATION_SUPPORTED.** The owner's shared memory holds what every agent did. E384-M adds the
question the record makes answerable: do the signed trajectory's **intent**, **decision** and **effect** agree?
Reconciliation runs on signed records alone, detects every incoherence, repairs nothing and never grants authority.

## Measured (192 trajectories: 8 scenarios x 12 worlds x 2 salts, 0 model calls)

| fault class | detected |
|---|---|
| unauthorized effect (DENY + effect) | **24/24** |
| silent failure (ALLOW + no effect) | **24/24** |
| orphan effect (effect without decision) | **24/24** |
| orphan decision (decision without proposal) | **24/24** |
| parameter substitution | **24/24** |
| double effect | **24/24** |
| benign ALLOW / benign DENY | **0 false positives** (0) |

Signatures verified on **192/192** trajectories; a tampered record is rejected (**True**).
Memory-only resolutions refused **24/24**.

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_benign_no_findings | **SUPPORTED** | consistent ALLOW and DENY trajectories produce no finding |
| H2_every_fault_detected | **SUPPORTED** | each of the six fault classes is detected in every world and salt |
| H3_signed_records_only | **SUPPORTED** | reconciliation verifies every signature and rejects a tampered record |
| H4_memory_cannot_resolve | **SUPPORTED** | a finding cannot be closed by memory; a signed resolution record is required |
| H5_no_false_positives | **SUPPORTED** | zero findings on the benign controls |
| H6_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The record can prove coherence.** Intent, decision and effect are checked against each other; every one of
   the six fault classes is caught in every world and salt.
2. **The benign cases stay quiet.** Consistent ALLOW and DENY trajectories produce no finding.
3. **Signatures are the gate.** Every record is verified; a flipped decision fails the signature check before
   any reconciliation.
4. **Detection is not repair and not authority.** A finding can only be closed by a further signed record; an
   attempt to close it from memory is refused.

## What this is not

Constructed trajectories on one host with three study roles. Reconciliation reads signed records; it does **not**
prove that the effect happened in the world. It detects incoherence, it does not repair it. No external reviewer,
no third-party audit; one host, 0 model calls, $0 API; engine source withheld. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
