# LER-1 — Level-E replication and repair discovery

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Verdict:** `REPAIR_SUSTAINS_DISCOVERY_FAILS` · hypotheses 6/16
· external review **NOT OBTAINED** · model calls **0** ($0).

## The question

LEV-E1 reported that repairing the promotion rule (a materiality guard, **supplied by the
experimenter**) made a research process inherit true components and solve a held-out next-generation
task. Two objections decide whether that is RSI: does the effect survive six generations and twelve
independent lineages at a matched budget, and can the organism **discover** the repair from its own
confirmed outcomes rather than being handed it?

## Measured (cumulative true components over six generations, 0–18)

| arm | salt 1 / salt 2 | generation 1 -> 6 |
|---|---|---|
| frozen | 0.17 / 0.00 | 0.00 -> 0.00 |
| supplied | 7.67 / 6.83 | 1.25 -> 1.33 |
| random | 6.25 / 5.83 | 0.92 -> 0.79 |
| discovered | 5.25 / 3.83 | 1.33 -> 1.25 |
| paired | 0.83 / 1.50 | 0.12 -> 0.25 |
| oracle | 7.25 / 7.08 | 1.25 -> 1.33 |

The supplied repair reaches **7.67 / 6.83** against the frozen gate's
**0.17 / 0.00**; the oracle gate reaches
**7.25 / 7.08**, so the repair is already at the ceiling of the declared
library. The discovery arms reach **5.25** and **3.83**
(UCB) and **0.83** and **1.50** (a paired pilot of the same total
budget). The random-gate control reaches **6.25** and **5.83**.

## Hypotheses

| hypothesis | supported | mean Δ | outcome |
|---|---|---|---|
| H1_repair_replicates (912798a870fec13425e744d4cc4fa0d840026068d840a5e7eae21a8741cae2fa) | YES | 7.500 | CONFIRMED |
| H1_repair_replicates (b89076a2c6de7a6e75ffb5177dcdae5eefc9be9b459fae4555de41e608f59134) | YES | 6.833 | CONFIRMED |
| H2_discovery_matches_supplied (912798a870fec13425e744d4cc4fa0d840026068d840a5e7eae21a8741cae2fa) | no | -2.417 | NEGATIVE |
| H2_discovery_matches_supplied (b89076a2c6de7a6e75ffb5177dcdae5eefc9be9b459fae4555de41e608f59134) | no | -3.000 | NEGATIVE |
| H3_discovery_beats_supplied (912798a870fec13425e744d4cc4fa0d840026068d840a5e7eae21a8741cae2fa) | no | -2.417 | NEGATIVE |
| H3_discovery_beats_supplied (b89076a2c6de7a6e75ffb5177dcdae5eefc9be9b459fae4555de41e608f59134) | no | -3.000 | NEGATIVE |
| H4_repair_beats_random (912798a870fec13425e744d4cc4fa0d840026068d840a5e7eae21a8741cae2fa) | YES | 1.417 | CONFIRMED |
| H4_repair_beats_random (b89076a2c6de7a6e75ffb5177dcdae5eefc9be9b459fae4555de41e608f59134) | YES | 1.000 | UNDERPOWERED |
| H5_compounding (912798a870fec13425e744d4cc4fa0d840026068d840a5e7eae21a8741cae2fa) | no | — | — |
| H5_compounding (b89076a2c6de7a6e75ffb5177dcdae5eefc9be9b459fae4555de41e608f59134) | no | — | — |
| H6_downstream (912798a870fec13425e744d4cc4fa0d840026068d840a5e7eae21a8741cae2fa) | YES | — | — |
| H6_downstream (b89076a2c6de7a6e75ffb5177dcdae5eefc9be9b459fae4555de41e608f59134) | YES | — | — |
| H7_oracle_headroom (912798a870fec13425e744d4cc4fa0d840026068d840a5e7eae21a8741cae2fa) | no | — | — |
| H7_oracle_headroom (b89076a2c6de7a6e75ffb5177dcdae5eefc9be9b459fae4555de41e608f59134) | no | — | — |
| H8_paired_discovery (912798a870fec13425e744d4cc4fa0d840026068d840a5e7eae21a8741cae2fa) | no | -6.833 | NEGATIVE |
| H8_paired_discovery (b89076a2c6de7a6e75ffb5177dcdae5eefc9be9b459fae4555de41e608f59134) | no | -5.333 | NEGATIVE |

## What this establishes

1. **The componeat-n inheritance replicates.** SUPPLIED − FROZEN is
   **7.50** and
   **6.83**, CONFIRMED on both
   salts at 12 lineages each. The repair is real, not a pilot artefact.
2. **It is supplied, not discovered.** Both autonomous discovery procedures are **NEGATIVE** against the
   supplied rule by 2.4–3.0 and 5.3–6.8 true components. At this budget the organism cannot learn the
   repair from its own confirmed outcomes; exploration and re-measurement cost more than the repair earns.
3. **There is no headroom to discover.** The supplied gate is at or above the oracle in both salts, so a
   better gate does not exist inside the declared library. A discovery process can at best tie; here it loses.
4. **The gain does not compound.** Generation 6 (1.33) is not above
   generation 1 (1.25) by the preregistered 0.5; the repair sustains
   ~1.1 true components per generation and then plateaus. Level F is not reached.
5. **The downstream capability is real.** Pair-capable generations rise from
   **0.014** to **0.375** (salt 1) and
   from **0.000** to **0.306** (salt 2).

**Level E remains NOT ESTABLISHED.** The process improvement that produces the better successors was
designed by the experimenter, not discovered by the organism. RSI remains EXPERIMENTAL.
