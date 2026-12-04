# E398-M — Final report: Revocation Freshness

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: REVOCATION_FRESHNESS_LAW_SUPPORTED.** E397-M put scope enforcement in the client. E398-M asks what happens when
the grant is revoked mid-session: a client that verifies once, or every T uses, admits exactly the uses inside
its cache window. Sessions use 30 times; revocation is at use 10; 40 sessions per policy.

## Measured

| policy | post-revocation uses accepted (total over 40 sessions) |
|---|---|
| CHECK_EVERY_USE | **0** |
| CACHE_ONCE | **800** (all 20 per session) |
| CACHE_TTL_5 | **0.0 mean** (0 in this alignment) |
| CACHE_TTL_10 | **0.0 mean** (0 in this alignment) |

False denials: **0**.

## Why the TTL arms read zero here

The preregistered run revokes at use 10, which is exactly a 5- and 10-use check boundary, so those clients
observe the revocation at once. The exposure is set by the **next check after revocation**, not by the policy
name alone. A descriptive (not preregistered) closed-form sweep over all 30 revocation offsets:

| policy | worst exposed uses | mean exposed |
|---|---|---|
| CHECK_EVERY_USE | **0** | 0.0 |
| CACHE_TTL_5 | **4** | 2.0 |
| CACHE_TTL_10 | **9** | 4.5 |
| CACHE_ONCE | **29** | 14.5 |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_check_every_use_is_safe | **SUPPORTED** | checking revocation at every use accepts zero uses after revocation |
| H2_cache_once_exposes_everything | **SUPPORTED** | verifying once accepts every post-revocation use |
| H3_ttl_is_the_exposure_bound | **SUPPORTED** | a TTL of T exposes at most T-1 post-revocation uses |
| H4_no_accept_after_a_post_revocation_check | **SUPPORTED** | every accepted post-revocation use lies inside the client's cache window |
| H5_no_false_denials | **SUPPORTED** | no pre-revocation use is denied by any policy |
| H6_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **Revocation is enforced at the next check.** Checking every use admits zero post-revocation uses.
2. **A cached decision is exposure.** Verifying once admits all 20 post-revocation uses; a TTL of T admits at most T−1.
3. **No false denials.** No pre-revocation use was refused by any policy.

## What this is not

Constructed sessions on one host; revocation is a boolean observed at a check; the server keeps serving the cached
grant and only the client's re-check is varied; no network delay is modelled. The alignment sweep is descriptive,
not preregistered. **D1:** the first run treated a revocation seen at a check as valid only for that use (not sticky)
and produced invalid counts; it is preserved as `E398-M_RUN_REPORT.v1.json` and the v1 freeze, and the fix was made
before a valid sealed run. One host, 0 model calls, $0 API; engine source withheld; external reviewer **NOT OBTAINED**. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
