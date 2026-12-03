# E157 executive summary

**CAIN-42 AGI–RSI research organism.** **AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL.**

E157 asked one bounded question: can the organism improve the research procedure that produces its improvements, and does the change survive a fresh-salt, held-out evaluation? It built a real research harness, froze a preregistration, opened a committed salt after the freeze, ran paired compute-matched arms, and published the negative results with the positive ones.

## What was measured

- **G1, evidence-guided sweep vs G0 random:** mean held-out gain difference **+0.0477** (95% CI [0.033209, 0.062183], one-sided p = 7.25e-10). G1 was accepted on capability.
- **G2, early stopping vs G1:** mean difference **+0.0000**; accepted on **efficiency**, not capability. The evaluation saving is a property of the early-stop rule by construction; the measured question was whether hidden accuracy held.
- **G3, failure-aware memory vs G2:** **REJECTED**. No compounding generation was demonstrated.
- **Model operator prior vs random:** **-0.0175**. The Claude prior did not beat random; the model-selected *direction* D3 was implemented by a human as G1 and did beat random. That distinction is reported.
- **Memory M4 vs M0:** **-0.0412**. Memory did not improve held-out performance; its value in E157 is the poisoning defect and the quarantine correction, not a capability claim.
- **Collective vs strongest single:** **-0.0201**. No collective advantage at equal budget.
- **Cross-domain transfer vs scratch:** **-0.0360**. Reported with its sign, whatever it is.
- **Fresh-salt replication:** +0.0489 (95% CI [0.034692, 0.06303], p=1.47e-10); valid 1.000 vs 0.933.
- **Security:** 27 scenarios blocked, 0 bypassed, 1 defect observed and corrected by quarantine.
- **Durability:** a short single-host kill/restart check with **0 effects after the kill switch**, **0 duplicate completions**, and a verified event chain. **No 24/7 soak and no host-reboot test.**
- **Public surfaces:** cainstudio.online, mcpgate.online, clawx.click and the Hugging Face static Space; **400 rotating interactive layouts** on the three homepages (120 built-in + 280 extension; 136 carry E157 evidence); Playwright Chromium verified the `/400` label and the E157 content on every surface.

## The honest conclusion

E157 found a **bounded, one-generation improvement of the research policy** and an **efficiency improvement**, not recursive self-improvement. The organism can select a better research action, execute it, and prove the effect on held-out data. It did **not** show that later generations improve the mechanism that produces improvements, and it did **not** show broad or external general intelligence. RSI remains EXPERIMENTAL.

**Promotion: NOT_PROMOTED as an RSI result.** The G1/G2 engineering results are accepted within the constructed microcosm. No third-party audit, no external benchmark, no AGI claim.
