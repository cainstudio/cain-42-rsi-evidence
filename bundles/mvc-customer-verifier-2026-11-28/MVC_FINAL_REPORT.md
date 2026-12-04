# MVC Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Engineering verification** (no preregistration claim; ordering disclosed): The tool and every check were fixed in code before the run, but the written plan was filed after the first successful run. The numbers are reproducible (deterministic tool over a fixed input) and are not presented as a preregistered confirmatory result.

## Result

**CUSTOMER_VERIFIER_SUPPORTED**. Tool `CUSTOMER_VERIFY.py` sha256 `9aa3c8d12687613f…`, 237 lines,
imports base64, hashlib, json, sys. Differential 100/100; attacks 24/24;
second host `dc1d323a8bd14fd0bdbe3aeb992df5fa` verified the tool + payload alone under `python3 -S -I`.

## Hypotheses

- **H1_differential**: SUPPORTED
- **H2_customer_verifies**: SUPPORTED
- **H3_stdlib_only**: SUPPORTED
- **H4_portable**: SUPPORTED
- **H5_clean_exit**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/mvc-customer-verifier-2026-11-28/> · auditor `verify_mvc_offline.py` (re-runs the shipped tool on the shipped payload)

## Limits

- The tool verifies Ed25519, canonical JSON and Merkle roots; it does not judge whether the missions' contents are true or useful.
- Pure-Python verification is slower than the reference library; speed is not measured as a claim.
- The ldger object is the MLR study's; the customer key is study-generated.
- The second host is in the same administrative domain.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
