# IOCP-1 — the intelligence operations control plane

**Verdict: `OPERATIONAL_CONTROL_PLANE_VERIFIED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

A capability that is verified on paper is not a capability that is running. IOCP-1 dispatches
three sealed capabilities through the production MCPGate interceptor with two authorization
layers (an Ed25519 intent permit and a single-use JIT capability), records every decision in a
signed hash-chained journal, and measures six things on tasks that were not used to build the
adapters.

## What was executed

| | |
|---|---|
| capabilities registered as OPERATIONAL | 3 (ACX 880, ORG-2 936, CAPA 877) plus 2 refusal controls |
| tasks dispatched | 36 (2 salts × 18), 35 correct |
| parity (governed path vs offline) | 36/36 in-process, 6/6 in a second OS process |
| refusal classes exercised | 7 × 2 salts |
| effects on refused paths | 0 |
| journal | 60 signed, chained entries |
| restart drill | SIGKILL after 12 appends; chain valid; replay refused; dispatch resumed |
| model calls / money | 0 / $0 |

## The five indicators (recomputed by the auditor, no composite score)

| KPI | value | meaning |
|---|---|---|
| KPI1 improver effectiveness | 0.23055555 | final process-selected policy minus the frozen baseline (META-1) |
| KPI2 recursive research productivity | 0.33333333 | held-out gain per generation (ORG-2 RSI-1) |
| KPI3 inheritance and reproduction | 1.0 | declared cross-campaign imports actually loaded |
| KPI4 generalization | 0.5125 | unfamiliar-family gain over the non-transferring baseline |
| KPI5 recursive compounding | 1 | consecutive replicated meta-steps (1 = the plateau) |

## Hypotheses

- **H1_activation_parity**: PASS
- **H2_zero_effect_refusals**: PASS
- **H3_restart_continuity**: PASS
- **H4_kpi_provenance**: PASS
- **H5_no_authority_from_memory**: PASS
- **H6_gate_refuses_unadmitted**: PASS

## Limits (full list in LIMITATIONS.md)

- three capabilities from constructed or benchmark microcosms; not customer workloads
- parity shares in-process code; it tests the operational wrapper, not the algorithm
- the second process is on the same host and the same administrator
- the service is loopback-only and **not mounted on any public host**
- no external reviewer; the five indicators are read from the same team's sealed records
- one run; no repeated-run variance is claimed

## Verify

    python3 verify_iocp_offline.py .
