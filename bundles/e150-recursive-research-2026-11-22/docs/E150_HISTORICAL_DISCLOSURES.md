# E150 Historical Disclosures and Remediation Matrix

CAIN-42 · FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Historical bundles are not edited. This file is the permanent record of what earlier reports left out or got wrong.

## Disclosures carried into the E150 lineage

| ID | Evolution | Finding | Found by | Disposition in history | Remediation from E150 on |
|---|---|---|---|---|---|
| HD-1 | E148 | First preregistered study (`657adc1b3`, 112 units) **abandoned** at 9 VERIFIED / 14 pending / 1 running after all generation-0 children failed their hidden gate; not mentioned in E148 reports | E149 audit | Rows preserved read-only (`artifacts/e149/baseline/e148_first_study_extract.json`) | Every study registers its disposition; abandoned studies are published with reason, timestamp, counts and results |
| HD-2 | E148 | Primary metric switched from the cost-aware reward to raw discoveries; G148 is worse on the cost-aware reward (−0.041 primary, −0.043 in E149) | E149 audit | E148 decision unchanged (INCONCLUSIVE) | E150 primary utility is the audited cost-aware reward; components published separately |
| HD-3 | E148 | "Equal compute" held per decision, not per task (+42 % queries) | E149 audit | — | E150 charges **every** task-evaluation in the research process to a hard total budget |
| HD-4 | E148 | Replication salt derived from a public constant | E149 audit | — | `os.urandom` salts, committed before use, revealed after sealing |
| HD-5 | E149 | G19 criterion mis-specified (byte identity under fresh signing keys) | E149 itself | G19 = FAIL kept | Narrow canonical-content comparator preregistered (see E149 audit) |
| HD-7 | E150 | First confirmatory + replication launch crashed at worker start-up (`e146`/`e141` missing from the code archive); 0 result rows; only an unused salt commitment exists | E150 itself | Records in `artifacts/e150/aborted_runs/attempt1/` (committed `429ed6aba` before relaunch) | Archive completeness now proven by an import-and-run check as `nobody` before launch |
| HD-6 | E149 | Frozen analysis stores `0.0` where the t distribution underflows | E149 itself | Public text reports `< 1e-300` | E150 analysis uses exact discrete tests (no float underflow to 0 in reported p) |

## Analysis-type labels (mandatory from E150)

`EXPLORATORY` · `ABANDONED` · `DIAGNOSTIC` (dev-only pilots) · `CONFIRMATORY` (preregistered, sealed) · `REPLICATION` ·
`POST_HOC` (computed after unblinding; never decides a gate).

## E150's own non-confirmatory runs (declared before the confirmatory run)

| Run | Label | Data | Purpose | Disposition |
|---|---|---|---|---|
| Engine smoke test (4 families, 1 meta run at 40k cap) | DIAGNOSTIC | dev problems, fixed seeds | timing; the meta run exhausted its budget | timing only |
| Dev pilot, 32 problems, G0 + object random search | DIAGNOSTIC | dev problems, salt `E150-DEV-PILOT-ONLY…` | power analysis | `artifacts/e150/baseline/dev_pilot.json`; G0 discovery 15.6 %, random search 18.8 % |
| Runner smoke test (placeholder researchers, 2 problems) | DIAGNOSTIC | random salt | pipeline check | output discarded |
