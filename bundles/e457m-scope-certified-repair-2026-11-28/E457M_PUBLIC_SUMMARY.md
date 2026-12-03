# E457-M — Scope-certified behavioural repair

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `SCOPE_CERTIFIED_REPAIR_SUPPORTED`.** Six of six run hypotheses held.

The last agent that knew the action is gone and **every record it wrote is retracted**. Exact recovery
is impossible: the surviving memory is all-even and the lost action `p4=(3 4)` is odd, so no word can
equal it. The colony nevertheless does the job on the inputs the job touches, and **certifies exactly
where its replacement agrees**.

| arm | 2 inputs | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| lost | 0/7 | 0/7 | 0/7 | 0/7 | 0/7 |
| **synth (salt 1)** | **7/7** | **7/7** | **7/7** | **6/7** | **0/7** |
| **synth (salt 2)** | **7/7** | **7/7** | **7/7** | **7/7** | **0/7** |
| unscoped (claims all) | 3/7 | 2/7 | 1/7 | 0/7 | 0/7 |
| primitive-only | 4/7 | 2/7 | 1/7 | 0/7 | 0/7 |
| oracle (parity ceiling) | 7/7 | 7/7 | 7/7 | 7/7 | 0/7 |

The best single replacement agrees on **5 of 7** points. The parity wall is exact: **no even
behaviour agrees with an odd action on any 6-point subset** (checked over all 2,520 even
permutations × 7 subsets). The scoped arm therefore solves **27/35** and
**28/35** — exactly the oracle's 28 solvable tasks on salt 2, one short on salt 1 — and **refuses** every 6-input task.
Applying one replacement blindly claims all 35 tasks and overclaims **29** and
**27**; the certified arm overclaims **0**.

The primitive-only search solves **3/21** and
**6/21** of the 3–5 input tasks against the memory's **20/21** and
**21/21**: the memory is the mechanism. **50 + 51**
signed entries; **4** real OS-process contributors; **0 model calls**, $0 API.

## Why this matters

A lost capability is not always recoverable, and pretending otherwise is the failure mode. The colony
now recovers **what can be recovered**, proves **what cannot**, and states the exact scope of every
replacement it issues. Exactness is replaced by a certificate.
