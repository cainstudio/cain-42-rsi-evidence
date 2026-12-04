# E330 — Limitations

- constructed feeds and constructed faults; the attacker is designed, not an optimal adversary
- each scenario is generated across 4 worlds and 2 salts; 192 rows total; one host; 0 model calls
- the verifier in the bundle checks the recorded attestation certificates and the decision rule; the engine source is withheld (IP rule), so it does not re-run the verifier
- the independent sources are modelled from one host in this experiment; a real deployment must obtain them from separate systems
- the contract covers freshness, monotonicity, chain integrity, internal consistency and cross-source equality; it does not prove the sources themselves are honest
- external reviewer NOT OBTAINED; same team wrote worlds, faults, contract and verifier
- no third-party audit; no model call; no API spend; not general intelligence
