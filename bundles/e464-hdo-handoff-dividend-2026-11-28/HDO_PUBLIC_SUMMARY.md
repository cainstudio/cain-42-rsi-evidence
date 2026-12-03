# HDO — The handoff dividend

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `HANDOFF_DIVIDEND_SUPPORTED`.** Six of six run hypotheses held.

A task is **two stages** of a four-step composition. **A** is the stage-1 specialist (0.95); **B** is
the stage-2 specialist (0.95); a non-specialist stage is **0.55**. The governed memory can carry the
**exact 64-value intermediate** from A to B. The budget is **72 stage-experiments**.

| arm | solved (of 24) | experiments | cost / solve |
|---|---|---|---|
| **exact handoff** | **21.38 / 21.60** | **48** | **2.25 / 2.22** |
| no handoff | 12.88 / 12.35 | 72 | 5.59 / 5.83 |
| hash only | 12.88 / 12.35 | 72 | 5.59 / 5.83 |
| 8-of-64 summary | 0.00 / 0.00 | 48 | — |
| churn, exact | 21.38 / 21.60 | 48 | 2.25 / 2.22 |
| churn, no handoff | 12.88 / 12.35 | 72 | 5.59 / 5.83 |
| forged, trusted | 0.00 / 0.00 | 48 | — |
| forged, verified | 12.88 / 12.35 | 72 | 5.59 / 5.83 |
| stage 1 only | 0 | 24 | — |
| stage 2 only | 0 | 24 | — |

**The handoff is the dividend.** The exact state lets the team run each stage at specialist
competence: **21.38 / 21.60** solves at **48** experiments. Without the
handoff, B repeats stage 1 at **0.55** and the team solves **12.88 /
12.35** at **72**. A hash is the same as no handoff; an 8-of-64 summary is
**worse** (0). The same holds after churn: **21.38 / 21.60**
vs **12.88 / 12.35**.

**A signature is not a true state.** Trusting 24 forged intermediates solves **0**; re-running
stage 1 detects the forgery and recovers **12.88 / 12.35**
at the receiver's competence. Verification restores the work; it cannot restore the sender's
competence.

**48** signed stage records per audit; the exact arm **replays exactly** from them
(22 = 22 and 22
= 22); chain and every signature verify; tenant isolation, replay refusal,
tamper detection and no-authority probes pass; a four-process drill wrote one chain with **4 distinct
PIDs**; **0 model calls**, $0 API.
