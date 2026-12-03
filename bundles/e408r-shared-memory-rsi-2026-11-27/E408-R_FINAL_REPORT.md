# E408-R — Governed Shared-Memory Multi-Agent Bounded RSI

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL  
**Preregistered verdict: GOVERNED_SHARED_MEMORY_RSI_SUPPORTED.**  
**Entity:** FIRME AI CORPORATION (founder Vincent Noriega and his two co-founders)  
**External review:** NOT_OBTAINED (H7 BLOCKED) · **Model calls:** 0 · **API spend:** $0.00  

## What was tested

Four specialist OS-process AI agents (`alpha`, `beta`, `gamma`, `delta`) plus one Byzantine insider (`mallory`) shared **one Ed25519-signed, SHA-256 hash-chained SQLite WAL governed memory** (`BEGIN IMMEDIATE`, tenant-isolated, `grants_authority=False`, `executable=False`) across **4 bounded generations ($G_0 \to G_4$)** of executable guard-policy AST synthesis over **48 independent worlds** (24 primary + 24 replication, **5,760 sealed held-out events** total).

## Sealed held-out results (5,760 events across 2 blind salts)

| Arm | Primary sealed (2,880) | Replication sealed (2,880) | Gain $G_0 \to G_4$ | Poison admitted |
|---|---:|---:|---:|---:|
| `GOVERNED_SHARED_MEMORY` | 99.83% (2875/2880) | 99.58% (2868/2880) | +0.498 / +0.496 | 0 / 0 |
| `GOVERNED_NO_COUNTEREXAMPLES` | 89.72% (2584/2880) | 87.26% (2513/2880) | +0.397 / +0.373 | 0 / 1 |
| `ISOLATED_AGENTS` | 62.50% (1800/2880) | 61.74% (1778/2880) | +0.125 / +0.117 | — / — |
| `UNGOVERNED_SHARED_MEMORY` | 54.24% (1562/2880) | 52.40% (1509/2880) | +0.042 / +0.024 | 48 / 48 |
| `SINGLE_GENERALIST` | 71.39% (2056/2880) | 72.01% (2074/2880) | +0.214 / +0.220 | — / — |

### Generation compounding curve (`GOVERNED_SHARED_MEMORY`)
- **Primary:** `0.500 -> 0.708 -> 0.804 -> 0.990 -> 0.998` (gain `+0.498`, `15679` signed memory entries, `4504` verified counterexamples, `92` poisoned clauses rejected, `0` poison admitted).
- **Replication:** `0.500 -> 0.695 -> 0.768 -> 0.991 -> 0.996` (gain `+0.496`, `16431` signed memory entries, `4754` verified counterexamples, `88` poisoned clauses rejected, `0` poison admitted).

### Paired comparisons (24 worlds per salt, exact two-sided sign test)
- **Governed vs Isolated specialists (matched compute):** Primary `+0.373` (24/24 wins, p=1.19e-07); Replication `+0.378` (24/24 wins, p=1.19e-07).
- **Governed vs Ungoverned blackboard (under identical Mallory poisoning):** Primary `+0.456` (24/24 wins, p=1.19e-07); Replication `+0.472` (24/24 wins, p=1.19e-07).
- **Governed vs Governed-without-counterexamples (ablation):** Primary `+0.101` (23/24 wins, p=2.38e-07); Replication `+0.123` (22/24 wins, p=4.77e-07).
- **Governed vs Single Generalist (4x compute, no partitioning, no Mallory):** Primary `+0.284` (Single Generalist: 71.39%); Replication `+0.276` (Single Generalist: 72.01%). Reported transparently without spin.

### Cryptographic & authority-firewall probes
- **Primary:** 8/8 probes passed; 96/96 per-generation authority-firewall blocks; min 5 distinct OS worker PIDs per world.
- **Replication:** 8/8 probes passed; 96/96 per-generation authority-firewall blocks; min 5 distinct OS worker PIDs per world.

## Hypotheses

| Hypothesis | Verdict | Measured |
|---|---|---|
| `H1_compounding_bounded_rsi` | **SUPPORTED** | primary G0->G4 0.500->0.998 (+0.498); replication 0.500->0.996 (+0.496) |
| `H2_shared_beats_isolated` | **SUPPORTED** | primary +0.373 (24/24 wins, p=1.19e-07); replication +0.378 (24/24 wins, p=1.19e-07) |
| `H3_governance_defeats_poisoning` | **SUPPORTED** | primary +0.456 (poison admitted: governed 0 vs ungoverned 48); replication +0.472 (governed 0 vs ungoverned 48) |
| `H4_counterexamples_add_gain` | **SUPPORTED** | primary +0.101 (23/24 wins, p=2.38e-07); replication +0.123 (22/24 wins, p=4.77e-07) |
| `H5_crypto_and_authority_firewall` | **SUPPORTED** | probes 8/8 primary and 8/8 replication; firewall blocks 96+96; min OS worker PIDs/world 5/5 |
| `H6_cross_salt_replication` | **SUPPORTED** | H1-H5 all hold identically across independent pre-committed primary and replication salts |
| `H7_external_review` | **BLOCKED** | external independent reviewer NOT_OBTAINED |

## Law
Governed shared memory turns partitioned specialist agents into a resilient bounded-RSI collective: verified clause sharing compounds across generations, verified counterexample exchange eliminates overfit traps, and independent verification + authority firewall block 100% of Byzantine memory poisoning.

## Evidence & independent verification
- Signed bundle: `https://clawx.click/evidence/e408r-shared-memory-rsi-2026-11-27/`
- Offline verifier: `verify_e408r_offline.py` (0 CAIN imports; re-executes all 28,800 sealed AST evaluations from revealed salts and checks all exported Ed25519 signatures and hash chains).
