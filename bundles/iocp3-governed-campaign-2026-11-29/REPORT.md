# IOCP-3 — a governed, budgeted, crash-resumable research campaign

**Verdict: `GOVERNED_CAMPAIGN_VERIFIED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

The campaign selects a surface-normalisation operator set for CLADDER reading. It is a real
improvement loop (evaluate candidates, keep the best, evaluate again), but **every experiment is
authorized and paid for**: budget reservation → intent permit → production MCPGate → single-use
JIT → compute → signed journal entry.

| | governed | ungoverned control |
|---|---|---|
| promoted | **FULL** | **FULL** |
| dev accuracy | 0.814024 | 0.814024 |
| evaluations | 2080 | 2080 |

| drill | result |
|---|---|
| hard budget (cap 1200) | spent **1200**, refusals **880**, 0 overruns |
| SIGKILL after 150 experiments | resumed, promoted **FULL**, duplicates **0** |
| journal | **4160** signed chained entries |
| latency | p50 **7848.1 µs**, p95 **13769.5 µs** |
| held-out (unseen_b) | BASE **0.585714**, FULL **0.814286**, promoted **0.814286** |
| model calls / money | 0 / $0 |

## Hypotheses

- **H1_outcome_parity**: PASS
- **H2_budget_enforced**: PASS
- **H3_crash_resume_identical**: PASS
- **H4_overhead_measured**: PASS
- **H5_journal_durable_no_authority**: PASS

The governed campaign reaches the **same** operator set as the ungoverned control at the same
evaluation count, the cap is enforced exactly, and a campaign killed mid-run resumes without a
duplicate experiment and ends identically. That is the operational claim; it is not a new RSI
result.

## D1 (disclosed)

Two measurement defects were fixed before this run: the adapter treated an empty operator list as
"use the default", so every arm ran the full normaliser and tied; and the ungoverned control
applied the survivor cap one round late. Both are preserved in `artifacts/iocp3/v1` and `v2`.
No threshold, salt, candidate set or hypothesis changed.

## Limits

- one constructed benchmark family (CLADDER combo_a dev rows) and one held-out family (unseen_b)
- the campaign is operator-declared (7 operator sets, 3 rounds); it is a governed loop, not a new search algorithm
- the overhead number includes solver time; the control plane's own share is not isolated
- single host, loopback boundary, one salt; no external reviewer
- the kill drill is one SIGKILL, not a soak

## Verify

    python3 verify_iocp3_offline.py .
