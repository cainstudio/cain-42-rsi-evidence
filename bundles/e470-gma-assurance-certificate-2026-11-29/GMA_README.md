# GMA — governed-memory RSI assurance certificate

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Record-level.** Each of the 12 bundles in the declared scope was copied to a clean
temporary directory and its **own** standalone auditor was run under `python3 -I`. The certificate
also checks each OMEGA seal (ALLOWED) and that the bundle's Merkle root matches the sealed root.

| | |
|---|---|
| bundles | 12 |
| record-valid | 12 |
| supported | 10 |
| negative (kept, labelled) | 2 |
| auditor checks passed | 104 / 104 |
| scope root | `edb6cd98b8f2a1e85e1ab33ae72a49349d7e1500ead81df9b75c519e4117f90d` |

**What this proves:** the published records are internally consistent, re-verify from clean copies,
and are bound to their seals. **What it does not prove:** that any claim about the world is true, or
that the work is independently reviewed. A `NOT_SUPPORTED` study stays `NOT_SUPPORTED` in the table.
