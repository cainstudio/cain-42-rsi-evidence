# E446-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**LIVE_SEALED_RETRIEVAL_SUPPORTED.** Six live decisions from cainstudio.online; 6/6 seals VALID,
6/6 bound; 6/6 records recovered under omission+forgery with 0 false
accepts; 6/6 seals `authorizes=false`; 2/2 denial records
recovered. The operators compose on the live evidence path.

## Evidence

- Bundle: <https://clawx.click/evidence/e446n-live-sealed-retrieval-2026-11-27/>
- Auditor: `verify_e446n_offline.py`
- Generated: 2026-11-27T20:13:02Z

## Limits

- Live integration: the six decisions were requested from cainstudio.online and their seals were checked by the live verify endpoint at run time; the public verifier checks the recorded evidence, not a re-fetch.
- The retrieved records are the evidence; the gateway is a live service and its state can change.
- The attack is declared: one index replica omits two records and one store replica forges two digests; it is not an optimal adversary.
- The pipeline is union + pinned hash + a decision-critical re-run, as in E427-N/E429-N/E440-N.
- This is not a security audit and it does not show the gateway is unbreakable.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
