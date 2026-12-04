# MVC — The customer-side verifier

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Result: `CUSTOMER_VERIFIER_SUPPORTED`** — an engineering verification, disclosed as such (plan filed after the run).

The evidence leaves our stack. **`CUSTOMER_VERIFY.py`** is one file, **237 lines**, importing only
`base64`, `hashlib`, `json`, `sys` — a pure-Python Ed25519 implementation plus the ledger checks. A customer runs
`python3 -S -I CUSTOMER_VERIFY.py payload.json` with **no packages installed**.

- **100/100** differential Ed25519 cases agree with the reference implementation (valid, corrupted
  signature, corrupted message, corrupted key).
- **24/24** attack classes rejected across both tenants; the clean ledger verifies.
- Import audit: **base64, hashlib, json, sys** — no CAIN import.
- A second host (`dc1d323a8bd1…`) verified **the tool and the payload alone**, under `-S -I`, and
  returned the same heads.

**The point:** a customer does not have to trust our software, our packages or our word — only the mathematics.
