# E169 Baseline

E168 (published, OMEGA-000000115) established the reader mechanism on blind G/H/I (+0.2167 vs 2× budget; replicated +0.2669; 83.3% document accuracy) but the RSI over the reader accepted nothing. The only dev-passing candidate had +0.0463 quality (95% CI −0.0173..+0.1099, p 0.086, n 18) and was rejected by the per-domain firewall. The second-order proposer Q1 produced +0.0725 dev vs Q0 +0.0463 but failed the REPAIR domain.

E169 changes the acceptance endpoint to **document accuracy** (the E168 failure mode was a saturated quality endpoint), doubles development tasks to 12/domain, uses 24 sealed tasks/domain (n=72), and adds a quality non-inferiority guard. API: haiku only, $1.0134 spent in E168, ~$8.99 balance, E169 cap $4.00. E167 is a published negative; E166 verifier 31/31.

Capability labels: LIVE = E166 evaluator, E168 governed reader, MCPGate. LOCAL = E168 RSI, E169 acceptance. SIMULATED = constructed documents. BLOCKED = official ARC/FIRE benchmarks, external reviewer, production MCPGate, PBFT.
