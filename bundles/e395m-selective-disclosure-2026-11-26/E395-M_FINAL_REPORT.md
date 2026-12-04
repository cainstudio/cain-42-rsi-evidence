# E395-M — Final report: Field-Level Selective Disclosure in a Governed Shared Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: FIELD_LEVEL_DISCLOSURE_SUPPORTED.** One governed shared memory gives every agent in a trust domain the same
view. E395-M adds the other half a customer needs: **scoped reads**. Each record carries a signed Merkle root over
its fields; a reader receives only the fields its scope allows, each with an inclusion proof, and recomputes the
signed root from the visible fields alone.

## Measured (60 records x 4 scopes = 240 views, 0 model calls)

| scope | fields served | views | verified |
|---|---|---|---|
| FULL | record_id, status, amount, payload, timestamp | 60 | **60/60** |
| ANALYST | record_id, status, amount, timestamp | 60 | **60/60** |
| AUDITOR | record_id, status, timestamp | 60 | **60/60** |
| NONE | — | 60 | **60/60 (empty)** |

Hidden field or value leaked: **0** across all 240 views. Forged visible field rejected:
**True**. Hidden payload absent from a restricted view: **True**.

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_full_scope_verifies | **SUPPORTED** | every FULL view carries all fields and verifies against the signed root |
| H2_scoped_reads_no_leak | **SUPPORTED** | restricted scopes serve only permitted fields; no hidden field or value appears |
| H3_visible_fields_recompute_root | **SUPPORTED** | a verifier recomputes the signed field root from visible fields and proofs |
| H4_forged_field_rejected | **SUPPORTED** | changing a visible field fails verification |
| H5_hidden_value_absent | **SUPPORTED** | a hidden payload value is absent from the served restricted view |
| H6_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **Scoping works without losing verifiability.** A reader with the ANALYST scope never receives the payload,
   yet can recompute the signed field root from the four fields it does see and their proofs.
2. **No hidden value leaks** in the serialized view, and a forged visible field fails verification.
3. **An empty scope is a valid, verifiable empty view** (the record id, root and signature remain).

## What this is not

Constructed records on one host with five fields and four fixed scopes. The proof shows that the visible fields
are part of the signed record; it does **not** prove the hidden values. Scope enforcement is a **server-side
field filter** — a malicious server could serve more, so clients must verify what they receive. One host,
0 model calls, $0 API; engine source withheld; external reviewer **NOT OBTAINED**; no third-party audit. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
