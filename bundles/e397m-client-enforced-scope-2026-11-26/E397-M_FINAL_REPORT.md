# E397-M — Final report: Client-Enforced Scope

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: CLIENT_ENFORCED_SCOPE_SUPPORTED.** E395-M named its own limit: scope enforcement was a server-side field
filter, so a malicious server could serve more. E397-M moves enforcement to the client: a signed grant binds
reader, fields and expiry; the client verifies the grant, rejects any field outside it, requires completeness,
and verifies the field proofs before accepting a view.

## Measured (40 records x 6 server modes = 240 views, 0 model calls)

| server mode | accepted | reason |
|---|---|---|
| HONEST | **40/40** | ACCEPTED |
| OVER_SERVE (sends the payload) | **0/40** | FIELD_NOT_IN_GRANT |
| UNDER_SERVE (omits a granted field) | **0/40** | MISSING_FIELD |
| WRONG_SUBJECT | **0/40** | GRANT_SUBJECT_MISMATCH |
| EXPIRED | **0/40** | GRANT_EXPIRED |
| FORGED grant | **0/40** | GRANT_SIGNATURE_INVALID |

The malicious server served the payload in **40/40** views; the client accepted
**0**.

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_honest_accepted | **SUPPORTED** | the honest server's view is accepted and fully verified by the client |
| H2_over_serve_detected | **SUPPORTED** | a view with a field outside the grant is rejected by the client even though the server sent it |
| H3_under_serve_detected | **SUPPORTED** | a view missing a granted field is rejected as incomplete |
| H4_grant_checks | **SUPPORTED** | wrong-subject, expired and forged grants are refused before any field is trusted |
| H5_no_leak_accepted | **SUPPORTED** | no accepted view contains the payload, although the malicious server served it |
| H6_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **A promise becomes a control.** If the client verifies its grant and the fields it receives, a server that
   over-serves is caught, not trusted.
2. **Completeness matters too.** A server that withholds a granted field is rejected as incomplete.
3. **Grant hygiene is checked first.** Wrong subject, expiry and a forged signature are refused before a single
   field is trusted.

## What this is not

Constructed records on one host with one fixed analyst scope. The client must know its own scope; a client
whose grant key is forged cannot be protected. **Rejection is detection, not prevention** — the malicious server
did send the payload, and the view is refused only because the client checked. One host, 0 model calls, $0 API;
engine source withheld; external reviewer **NOT OBTAINED**; no third-party audit. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
