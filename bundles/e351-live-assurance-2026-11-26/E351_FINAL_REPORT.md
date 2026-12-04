# E351 — Final report: Live Operational Assurance

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: LIVE_ASSURANCE_ATTESTED.** The 2026-11-26 incident showed that a transient replica
catch-up can make the public surface look degraded while the cluster is safe, and that the
governance e2e was structurally wrong. E351 turns the post-incident checks into a signed,
fail-closed attestation of the live organism.

| quantity | result |
|---|---|
| samples (10 s apart) | **3** |
| samples attested | **3 / 3** |
| cain-mr-01 lockstep + HEALTHY | **3 / 3** |
| cain-mr-03 lockstep + HEALTHY | **3 / 3** |
| public governance e2e PASS | **3 / 3** |
| continuous verification ALL PASS + fresh | **3 / 3** |
| hourly proof fresh + agreeing + quorum | **3 / 3** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_cluster_mr01 | **SUPPORTED** |
| H2_cluster_mr03 | **SUPPORTED** |
| H3_governance | **SUPPORTED** |
| H4_continuous | **SUPPORTED** |
| H5_proof | **SUPPORTED** |
| H6_all_samples | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Both clusters are in lockstep.** cain-mr-01: **4/4** reachable, same
   height/state/view, health **HEALTHY**, height **143754**. cain-mr-03:
   **4/4**, same height/state/view, health **HEALTHY**, height
   **800103**.
2. **The public governance path passes.** The e2e returned **PASS** with tally
   **[3.0, 0]**, finalize **passed**, and the proposer's own vote refused with
   **409**.
3. **Continuous verification is green and fresh.** Latest status **ALL PASS**
   (9/9) at **2026-11-26T11:18:12Z**, age **338.6 s**.
4. **The hourly proof is fresh and quorum-backed.** **MINIMUM_QUORUM**, agreement
   **True**, quorum participants **3**, at
   **2026-11-26T11:23:12Z**, age **38.6 s**.
5. **Fail-closed.** A missing or unreadable source is recorded as a typed failure and makes the
   sample unattested; it is never a pass.

## What this does not show

This is a **live operational attestation, not a capability or intelligence result**. Both clusters are
vendor-operated on hosts in one administrative domain; this is not an independent witness. The
governance e2e is a public-path test with accounts under `/root/cain-audit-1004`, not a third-party
audit. The hourly proof is the published operational proof, not a consensus safety proof of every
past sequence. A 3-of-4 proof is accepted as SAFE (normal finality); full participation is reported,
not required. Three samples 10 s apart catch a transient, not a multi-hour soak. 0 model calls, one
host, external reviewer NOT OBTAINED, engine source withheld.

## Evidence

The bundle carries the preregistration and freeze, all 3 live samples with every raw
check, the row chain, the manifest, the deviations and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
