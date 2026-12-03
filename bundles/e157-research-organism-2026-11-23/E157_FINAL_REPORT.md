# E157 final report — governed autonomous research organism

**Generated:** 2026-11-23T15:24:21Z · **Preregistration:** `e9528bac1ec9a97a5b55f9f7d7e45bd5745a7d6b063b4ab6c0f560d5daae472f` · **Source commit:** `e432fd2272689207b96d975eb2b0b64a260e56e7`

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

## 1. Scope

CONSTRUCTED_MICROCOSM_ONLY: constructed rule-identification tasks plus a public-data reproducibility check; not an external benchmark, not general intelligence

The work is a constructed microcosm: binary rule-identification tasks, a human-designed operator library, a fresh-salt hidden evaluation, and a public-data reproducibility check. It is not an external benchmark and not evidence of general intelligence.

## 2. Forensic reconciliation

E154 is complete Phase 1 (23 API requests, $0.3397, 20 verified sources, research directions, no capability gain). E155 and E156 are preregistered and still running, so they have **no results to cite**. E152 has one development-gate acceptance and no sealed confirmation. E153 is preregistered and not started. E150's 43% compute reduction is guaranteed by smaller settings and its discovery non-inferiority interval crosses the margin (E150_ERRATA).

## 3. Primary result: G1 vs G0

- G0 random: mean gain +0.1531, valid rate 0.920, fits 4296
- G1 sweep: mean gain +0.2008, valid rate 1.000, fits 3600
- paired difference: +0.0477 (95% CI [0.033209, 0.062183]), one-sided p = 7.246e-10
- Holm-adjusted p vs random: 5.071936299216192e-09
- unseen families (parity4, majority, noisy_conj): +0.0568 (95% CI [0.021641, 0.091993], p=9.820e-04); valid 0.942 vs 0.858
- fresh-salt replication: +0.0489 (95% CI [0.034692, 0.06303], p=1.468e-10); valid 1.000 vs 0.933

## 4. Successor generations

- G1_vs_G0: capability_accept=True, efficiency_accept=True, fits/valid child=24.0, parent=31.13
- G2_vs_G0: capability_accept=True, efficiency_accept=True, fits/valid child=20.96, parent=31.13
- G2_vs_G1: capability_accept=False, efficiency_accept=True, fits/valid child=20.96, parent=24.0
- G3_vs_G0: capability_accept=True, efficiency_accept=True, fits/valid child=20.178, parent=31.13
- G3_vs_G2: capability_accept=False, efficiency_accept=False, fits/valid child=20.178, parent=20.96

**No generation after G2 was accepted. G3 is rejected. There is no compounding RSI evidence.**

## 5. Memory, transfer, collective, public data

- Memory: M0_none mean +0.1868; M1_recent mean +0.1798; M2_evidence mean +0.1464; M3_causal mean +0.1464; M4_hierarchical mean +0.1456; M5_adaptive mean +0.1464
- Poison: M2 adopts the poisoned operator; M4/M5 quarantine it. This is a real defect and a real governance correction, not a memory capability gain.
- Transfer vs scratch: -0.0360 (p=0.9987); vs random prior: +0.0136; vs contextual: -0.0892.
- Collective vs single: -0.0201 (p=0.9941); 3 distinct worker PIDs.
- Public data: random 0.9307, sweep 0.9214, early 0.9214, random-forest reference 0.9271.
- Public-data negative: the constructed-domain sweep did **not** beat random on public data (and is slightly below the random-forest reference). The G1 gain is bounded to the constructed families; it did not transfer to public tabular data.
- **No novel scientific discovery is claimed.** This is a reproducibility check on public data.

## 6. Meta-level: improving the improvement mechanism

- evidence-selected vs random-selected strategy: +0.0155 (p=0.152, n=4); underpowered.
- memory-selected vs random-selected: +0.0155 (p=0.152).

## 7. Governance, security, durability

- Security lab: 27 blocked, 0 bypassed, 1 defect observed.
- Durability: 51.71 s actual, {'DONE': 283, 'LEASED': 3, 'QUEUED': 614}, 0 effects after the kill switch, 0 duplicate completions, chain {'ok': True, 'events': 290, 'head': '226dafbbb5e83ab966b9d8365182ef5a3a204b675f8cc6255fed9651b57afc91'}. Host reboot BLOCKED; not a 24/7 soak.
- The research loop never calls the production MCPGate boundary. The boundary is the authority; a returned configuration is data. Memory never grants authority.

## 8. Public surfaces and live verification

- cainstudio.online/e157.html, mcpgate.online/e157.html, clawx.click/e157.html and the Hugging Face static Space all serve the same E157 snapshot and signed bundle.
- The three homepages run **400 rotating interactive layouts** (120 built-in + 280 extension). 136 layouts carry E157 evidence; every E157 layout has an interactive module backed by `/e157-snapshot.json`.
- Playwright Chromium verified the rendered `/400` label on all three homepages, the E157 headline (+0.0477), the AGI/RSI status and the verifier instruction on all four surfaces. The Hugging Face Space is static and serves the E157 page; it does not run the 400-layout portal.
- The RSI record (`rsi-record.json`) carries the E157 row on all three sites; the identity generators place 'CAIN-42 is an AGI–RSI superorganism' on every public page, with the mandatory AGI/RSI qualifier.

## 9. What is supported and what is not

**Supported within the constructed microcosm:** G1 (evidence-guided sweep) beats G0 (random) on fresh-salt held-out tasks and on unseen constructed families; G2 (early stop) preserves hidden accuracy with fewer candidate evaluations; the durable queue recovers from a worker kill with no duplicate completion and zero effects after the kill switch; the poisoned-memory quarantine works. **The public-data check is negative: the constructed-domain gain did not transfer** (sweep 0.9214 vs random 0.9307; random-forest 0.9271).

**Not supported / not established:** compounding recursive self-improvement; later generations improving the improver's yield; memory improving capability; collective intelligence beating the strongest single worker; cross-domain transfer (see measured sign); broad or external general intelligence; AGI; third-party verification; 24/7 operation.

## 10. Limitations

- constructed domains built by the same team that wrote the evaluator
- operator library is human-designed; no model wrote accepted procedure source
- one local host; no external reviewer; no third-party audit
- self-generated evidence key (integrity, not identity)
- no GPU models, no neural weights, no remote model calls in the research loop
- the public-data check is not a novel scientific discovery

## 10. Reproduction

Run `python3 -I verify_e157_offline.py .` in the bundle. The verifier imports no CAIN code and recomputes file hashes, Merkle root, signature, preregistration hash, salt commitment, primary statistics, lineage and claims. `REPRODUCE.md` lists the exact commands.
