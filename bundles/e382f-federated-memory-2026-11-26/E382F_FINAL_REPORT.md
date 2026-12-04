# E382-F — Final report: Federated Governed Memory across Trust Domains

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: FEDERATED_GOVERNED_MEMORY_SUPPORTED.** A single-host two-domain store, two salts. Domain A has 30
signed, hash-chained records; B has 19. A record is visible inside its domain by default. A foreign
domain sees nothing without a signed, scoped grant; the grant is revocable; forged, expired and
wrong-grantee grants expose nothing; cross-domain writes are refused; every hit is non-authorizing.
0 model calls, 0 API.

## Measured checks

| check | result |
|---|---|
| A reads its own domain | **30/30** |
| B reads its own domain | **19/19** |
| B reads A without a grant | **0** |
| A→B grant (action/result, m1) | exposes **20/30**, exactly the scope |
| after revocation | **0** A records |
| forged / expired / wrong-grantee | **0** records exposed each |
| cross-domain write | **refused** (`CROSS_DOMAIN_WRITE`) |
| memory-only authority | **refused**; every hit `grants_authority:false` |
| chains (A, B) | **valid**; a direct flip is detected; the restore is clean |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_intra_domain_visibility | **SUPPORTED** | each domain reads all of its own records (A 30/30, B 19/19) |
| H2_cross_domain_default_deny | **SUPPORTED** | a foreign domain reads 0 without a grant |
| H3_scoped_signed_grant | **SUPPORTED** | a signed grant exposes exactly its kinds and mission (20/30 A records; no 'record' kind) |
| H4_revocation | **SUPPORTED** | revocation stops cross-domain access (0 A records after revoke) |
| H5_forged_expired_wrong_grantee | **SUPPORTED** | forged, expired or wrong-grantee grants expose nothing |
| H6_no_cross_write_no_authority | **SUPPORTED** | cross-domain writes refused; every hit non-authorizing; memory-only authority denied |
| H7_chain_and_tamper | **SUPPORTED** | both chains verify; a direct flip is detected; the restore is clean |
| H8_external_review | **BLOCKED** | external review NOT OBTAINED |

## The finding

**Cross-domain memory is explicit, scoped, signed and revocable — and it never authorizes.** One
governed shared memory within a trust domain is the owner's pillar; across domains, the boundary is a
**signed read scope**, not a trust transfer. A foreign agent sees exactly the grant's kinds and mission,
loses access on revocation, and cannot write into the source domain. Every hit remains evidence:
`grants_authority:false`, `authority_effect:"none"`, `executable:false`.

## What this does not show

Constructed agents, records and grants on one host; a single SQLite database per run; signatures and
chains detect tampering on read, not prevent a write to the file; the grant is a read scope, not a
trust transfer; tenant isolation is two domains in one store, not a distributed multi-host guarantee;
0 model calls; engine source withheld; external reviewer **NOT OBTAINED**.
