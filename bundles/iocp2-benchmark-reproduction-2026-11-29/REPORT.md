# IOCP-2 — operating the stack on a full held-out benchmark family

**Verdict: `OPERATIONAL_BENCHMARK_REPRODUCTION_VERIFIED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

IOCP-1 proved a task can be dispatched under governance. IOCP-2 asks whether the operational
path can reproduce a **sealed benchmark result exactly**, on every row of a held-out family, at
scale, with injected refusals, and with a fourth capability activated.

| | |
|---|---|
| tasks dispatched | **2058** (2040 ACX `unseen_b` + 18 IOP parity) |
| parity with the offline reference | **2058/2058** |
| ACX `unseen_b` accuracy via governance | **0.880882** |
| ACX sealed `FULL` accuracy (seal 880) | **0.880882** |
| difference | **0.0** |
| injected expired permits | **15**, effects **0** |
| IOP-1 Walsh support recovery | **18/18**, accuracy **1.0** |
| journal | **2074** signed chained entries |
| latency | p50 **8029.7 µs**, p95 **14510.8 µs** |
| wall clock | **26.63 s** |
| model calls / money | 0 / $0 |

## Hypotheses

- **H1_parity_all**: PASS
- **H2_sealed_benchmark_reproduced**: PASS
- **H3_injected_refusals_zero_effect**: PASS
- **H4_fourth_capability_activated**: PASS
- **H5_journal_durable**: PASS
- **H6_no_authority_from_memory**: PASS

## The five indicators (unchanged; recomputed by the auditor)

| id | value |
|---|---|
| KPI1 | 0.23055555 |
| KPI2 | 0.33333333 |
| KPI3 | 1.0 |
| KPI4 | 0.5125 |
| KPI5 | 1 |

Activation coverage rises from 3 to 4 verified capabilities. KPI5 remains **1**: the plateau.

## Limits

- one external benchmark family (CLADDER unseen_b); the other five are not reproduced here
- the ACX split salt is public, so this is reproduction of a sealed result, not an independent benchmark
- the IOP parity tasks come from the sealed generator with clean labels
- parity shares in-process code; the wrapper is what is tested
- single host, loopback boundary, one run; no external reviewer

**D1 (disclosed):** the first IOCP-2 run injected refusals by skipping the request, which removed
those rows from the scored set (measured 0.8806 vs sealed 0.8809). The injection now refuses the
request with zero effects and then re-issues it with a valid permit, so all 2040 rows are scored
and the result reproduces exactly. No threshold, task, salt or hypothesis changed.

## Verify

    python3 verify_iocp2_offline.py .
