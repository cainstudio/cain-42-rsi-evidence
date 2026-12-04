# E150 Reviewer Kit

1. Integrity + every verdict from raw rows (Python stdlib only, no CAIN imports): `python3 -I verify_e150_offline.py .`
2. Tamper fixtures (7 modifications, each must be rejected): `python3 -I tamper_fixtures.py . out.json`
3. Re-run: `git archive 4a7921c3e` of the CAIN repository with `cain/cain2027/unified/{e141,e145,e146,e148,e150}`,
   `artifacts/e150/{preregistration.json,chains}`, `scripts/evolution150`; numpy 2.5.3; then
   `python3 scripts/evolution150/run_confirm.py --code . --prereg artifacts/e150/preregistration.json --chains artifacts/e150/chains/chains.json --out out --salt-hex <raw/run.json salt>`
   and compare `out/rows.jsonl` with `raw/rows.jsonl` after removing only the `signature` field (any other difference is a failure).
4. Blind: omit `--salt-hex` to evaluate the frozen researchers on problems nobody has seen.

Read with: `E150_FINAL_REPORT.md` (headline and limits), `E150_HISTORICAL_DISCLOSURES.md` (HD-1…HD-7).
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
