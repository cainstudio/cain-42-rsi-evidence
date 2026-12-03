# E184 errata — public verification is record-level (IP withholding)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## H6 deviation, disclosed
The preregistration's H6 asked for a standalone verifier that re-executes the engine from the revealed salts.
After the run, the CAIN-42 public-IP guard flagged the engine source (`engine_domain.py`, `engine_stack.py`,
`tasks.py`) inside the public bundle. Under the owner's rule that CAIN-42 source stays private, the engine
source is **withheld**. This is a post-run deviation and is recorded here rather than hidden.

## What the public verifier does
`verify_e184_offline.py` (public) checks, without importing CAIN code:
- the Ed25519 signature, file hashes and Merkle root of the signed bundle;
- the frozen preregistration hash, the engine SHA-256 commitments, and that the engine source is absent;
- the three salts committed before the run and revealed after it;
- every 48-task sealed manifest (12 per concept count, unique UIDs, manifest SHA-256);
- every per-replication row, every per-step exact McNemar comparison, the pooled Holm decision and the verdict;
- the E183 exploratory context, the tamper-evident chain, and the mandatory status line.

It does **not** re-execute the solver. It therefore verifies the signed **record**, not the engine's behavior.

## What the private verifier does
The full verifier and engine were saved in the private vault before withholding. It re-executed the three
replications from the revealed salts and passed **39/39** checks, including 13/13 tamper fixtures (8 re-signed
semantic). An auditor with the private vault can reproduce the run. The public claim remains bounded by this
limit; no public surface says the public verifier re-executes the engine.

## No result change
The confirmatory result is unchanged: pooled G1 vs G0 38/0 (p 3.6e-12), G2 vs G1 23/0 (p 1.2e-7), both Holm
<0.05; 2× control flat; retention held; capabilities 11/12, 12/12, 11/12. E184 remains confirmatory **inside**
the constructed four-concept domain; E183 remains exploratory; no general RSI claim.
