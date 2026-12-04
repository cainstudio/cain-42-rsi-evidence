# E297 — Final report: public claim consistency audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## What it is
A local audit of the public claim ledger against the sealed snapshots, the OMEGA seal index and the evidence pages. **It adds no scientific claim.** Findings are reported; other sessions' claims are not edited.

## Scope
- **60** claims mapped to **78** snapshots.
- **16** claim-status defects: **9** snapshots with no formal verdict, **5** label mismatches, **2** claims that understate a supported snapshot.
- **2** sealed snapshots whose seal is not present in the seal index.
- **0** missing local evidence pages.
- **18** total defects.

## Findings
- **No claim overstates a formal verdict.** The dangerous direction is clean.
- **2 claims understate:** E259 and E263 are marked NOT_SUPPORTED while their snapshots carry a `_SUPPORTED` verdict; the wording in the claims says the decisive sub-hypotheses failed, so this is a **labeling inconsistency**, not a hidden success.
- **9 snapshots have no formal verdict** (integration or incomplete rows); their claims use PARTIAL/INTEGRATION.
- **E248 and E262 seals are not in the seal index** — a record gap, not a claim of falsity.
- **All checked evidence pages resolve locally.**

## Verdict: **AUDIT_FOUND_DEFECTS**

The public record is **not fully consistent**. The defects are listed in the signed bundle; they should be fixed at the source (claim wording or seal index), not hidden by the audit. No claim was promoted.

## Limits
- Local files only; HTTP status not checked.
- Claim status compared by category, not wording.
- Other sessions' claims reported, not edited.
- No external reviewer.
