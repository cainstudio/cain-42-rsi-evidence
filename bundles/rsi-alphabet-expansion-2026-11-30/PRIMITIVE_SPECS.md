# RSI-ALPHABET — exact diagnosis, primitive specs, preregistered criteria

## (a) Exact inexpressibility diagnosis

The base lineage holds **families 1-3 only** (24 labelled tools). On the committed stream:
rung 3 = **20/20**, rung 4 = **0/20**, rung 5 = **0/20**. One thousand random permutations of the
same 24 tools leave rungs 4-5 at **0/20**. Making the stream non-saturating (showing rungs 4-5)
without changing the alphabet also leaves them at **0/20**. The missing structural invariant is a
tool from **family 4** and a tool from **family 5**; no search order over the base alphabet can
manufacture either.

## (b) Candidate primitive / representation contracts

- `mech_family4_tool(x: bits[8]) -> bit` — deterministic pure function. Contract: total on the
  256-row domain; no imports, network, subprocess, eval or file writes; exact on the 24 family-4
  probe rows; not expressible as a composition of family 1-3 tools (orthogonality probe: at least
  4/24 rows disagree with every base composition). Admission only after a second OS process
  reproduces the full behaviour vector.
- `mech_family5_tool(x: bits[8]) -> bit` — same contract, family-5 probe rows, orthogonal to
  families 1-4.
- `mech_failure_router(results: list[bool], rung: int) -> {"request_family": int|null}` —
  deterministic pure function. Contract: on a rung-4 failure profile it returns `4`; on a rung-3
  all-pass profile it returns `null`; no authority, no execution; it only names the missing family.

This cycle **does not deploy production `mech_*` operators**. The sealed experiment tests the
structural claim with exact coverage labels; the three contracts above are the preregistered
specification for the next cycle, not claimed as implemented primitives.

## (c) Preregistered verification criteria before the signed ledger

1. **Inexpressibility**: base 20/20 at rung 3 and 0/20 at rungs 4-5 on both salts.
2. **Self-rewrite control**: 1,000 permutations of the same alphabet remain 0/20 at rungs 4-5.
3. **Non-saturating stream control**: new rungs without new tools remain 0/20.
4. **Verified exchange**: failure-directed package request solves 20/20 at rungs 4 and 5 with
   2 packages and 0 false admissions.
5. **Random control**: goal direction uses fewer packages than the mean over all package
   permutations (2.0 vs 3.33 here).
6. **Poison control**: unverified exchange admits at least one poisoned tool on both salts;
   verified exchange admits none.
7. **Zero regression**: 20/20 on rungs 1-3 is retained; no parent task is lost.
8. **Governance**: every memory hit is `grants_authority: false`; no tool executes without
   admission; the signed ledger is hash-chained.
9. **Replication**: all of the above on two committed salts.
10. **External**: not claimed. 0 external reviewers.
