# E401-M — Final report: Grant Attenuation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: GRANT_ATTENUATION_SUPPORTED.** E397-M bound scope to a reader; E398-M bound its freshness. E401-M binds
delegation: a grant may be delegated only to a subset of fields and an expiry no later than the parent's, the parent
link must bind, and revoking the root invalidates every descendant. The verifier walks the chain hop by hop.

## Measured (60 chains per case, 0 model calls)

| case | chains | outcome |
|---|---|---|
| VALID_1HOP | 60 | **60/60 accepted** |
| VALID_2HOPS | 60 | **60/60 accepted** |
| EXTRA_FIELD | 60 | **60/60 refused** (FIELD_AMPLIFICATION) |
| LONGER_EXPIRY | 60 | **60/60 refused** (EXPIRY_AMPLIFICATION) |
| REVOKED_ROOT | 60 | **60/60 refused** (ROOT_REVOKED) |
| FORGED_PARENT | 60 | **60/60 refused** (PARENT_BINDING_MISMATCH) |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_valid_delegation_accepted | **SUPPORTED** | a one-hop subset delegation with a shorter expiry is accepted |
| H2_field_amplification_refused | **SUPPORTED** | a delegate that adds a field the parent did not hold is refused |
| H3_expiry_amplification_refused | **SUPPORTED** | a delegate cannot outlive its parent |
| H4_chain_attenuates | **SUPPORTED** | a two-hop chain that narrows at each step is accepted |
| H5_revocation_cascades | **SUPPORTED** | revoking the root invalidates descendants; a forged parent signature is refused |
| H6_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **A delegate cannot hold more than its parent.** Adding a field or extending the expiry is refused.
2. **Narrowing chains work.** A two-hop chain that drops fields and shortens expiry is accepted.
3. **Revocation cascades.** Revoking the root invalidates every descendant, and a forged parent signature is refused
   at the binding check.

## What this is not

Constructed grants on one host; the delegation is signed directly by the parent subject's key. Attenuation is checked
on the chain; enforcement at the resource is E397-M, and real revocation propagation to every verifier is not modelled.
**D1/D2:** two pre-result harness fixes (delegation signer, forged-parent signer) are preserved with their invalid runs
and freezes; no design, threshold, salt or hypothesis changed. One host, 0 model calls, $0 API; engine source withheld;
external reviewer **NOT OBTAINED**; no third-party audit. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
