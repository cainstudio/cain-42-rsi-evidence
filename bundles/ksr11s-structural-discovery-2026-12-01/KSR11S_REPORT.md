# KSR-11S — diagnosis-guided structural discovery

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
**Verdict:** **PARTIAL** (7/12 confirmed)

## What was tested

The KSR-8 plateau came from mutating a fixed scalar priority vector. KSR-11S searches a typed expression space and adds a structure-class diagnosis seeded from development rows. v1 (undirected structural search) was NOT_SUPPORTED and is preserved; v2 adds the diagnosis after that negative, on fresh salts.

| arm | mean sealed accuracy |
|---|---|
| human | 0.6784 |
| scalar | 0.6677 |
| random | 0.5836 |
| struct | 0.6889 |
| credit | 0.7088 |
| restart | 0.6967 |
| double | 0.7256 |
| diag | 0.8651 |
| diag_credit | 0.8651 |

## Results

- **H1_DIAG_GT_HUMAN**: SUPPORTED
- **H2_DIAG_GT_STRUCT**: SUPPORTED
- **H3_DIAG_GT_RANDOM**: SUPPORTED
- **H4_DIAG_GT_SCALAR**: SUPPORTED
- **H5_DIAG_CREDIT_GT_DIAG**: NOT_SUPPORTED
- **H6_DIAG_GT_RESTART**: SUPPORTED
- **H7_DIAG_GT_DOUBLE**: SUPPORTED
- **H8_DIAG_TRANSFER_GT_COLD**: SUPPORTED
- **H9_MULTIGEN**: NOT_SUPPORTED
- **H10_NO_REGRESSION**: NOT_SUPPORTED
- **H11_SHUFFLED_LABELS**: NOT_SUPPORTED
- **H12_EXTERNAL_REPRODUCTION**: NOT_SUPPORTED

## Limits

- constructed 8-feature boolean microcosm; the diagnostic template family and the search grammar are operator-declared
- the diagnosis reads development rows only; the sealed split is never read during search
- no model calls, no weights trained, one host
- v1 (undirected structural search) was NOT_SUPPORTED and is preserved, not relabelled
- parity-like families are designed to require structure; other classes are not tested
- external reproduction NOT OBTAINED (0 attestations)

External reproduction: **0** (EXTERNAL_REPRODUCTION_PENDING).
