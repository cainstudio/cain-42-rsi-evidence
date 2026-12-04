# E331-R — Limitations

- private staging copy of the frozen public surface; the live sites are not mutated by this run
- 16 injected defect classes and 4 clean scenarios; 4 worlds per class per salt; 2 salts; 160 rows
- the repairer is deterministic and allowlisted; the defect injectors are designed, not an optimal adversary
- 2-of-3 cross-replica consensus is the repair oracle; three replicas on one host are not three independent systems
- signed evidence bundles are never repaired: tamper, unknown blocks, injection, unknown schemas and a page missing from every replica are refused and escalated
- the bundle verifier recomputes the hypotheses and the verdict from the raw rows; the engine source is withheld (IP rule)
- external reviewer NOT OBTAINED; same team wrote the detector, injectors, repairer and verifier
- no third-party audit; 0 model calls; $0 API spend; not general intelligence
