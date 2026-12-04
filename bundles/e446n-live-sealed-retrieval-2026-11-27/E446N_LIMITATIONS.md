# E446-N Limitations

- Live integration: the six decisions were requested from cainstudio.online and their seals were checked by the live verify endpoint at run time; the public verifier checks the recorded evidence, not a re-fetch.
- The retrieved records are the evidence; the gateway is a live service and its state can change.
- The attack is declared: one index replica omits two records and one store replica forges two digests; it is not an optimal adversary.
- The pipeline is union + pinned hash + a decision-critical re-run, as in E427-N/E429-N/E440-N.
- This is not a security audit and it does not show the gateway is unbreakable.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

- Live HTTP is not reproducible offline; the recorded evidence is the artifact.
- The attack is declared, not optimal.
- The public verifier checks the record, not a re-fetch of the gateway.
- No external reviewer; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
