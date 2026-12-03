# E237 — Research bibliography (frontier review, 2026)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Scope: recursive self-improvement (RSI), autonomous research agents, agent memory/forgetting, evidential standards for RSI claims. Reviewed 2026-11-25. These are **public external works**; CAIN-42 claims **no affiliation, partnership, integration or reproduction** of them. Numbers below are as reported by their authors, not re-run by CAIN.

## A. RSI systems

| Work | What was demonstrated | What remains open | Relevance to E237 |
|---|---|---|---|
| **AIDE² — Recursive self-improvement of AI research agents** (Srikanth, Zhao, Xu, Wu, Jiang; arXiv:2609.26457, Sep 2026) | Two-loop system: an outer agent rewrites the inner research agent. In an 8-day autonomous run, **100 outer steps**, **7 accepted improvements**, gains transferred to held-out benchmarks; beat a hand-tuned agent on held-out tasks; prompt size reduced 7×–50× across benchmarks; it repaired a broken evaluation instead of exploiting it. | The outer loop's own policy is human-designed; cost is high; the base model is frozen; the evidence is a preprint, not an external audit. | Defines the strongest public RSI demonstration. E237 does **not** reproduce it (no frontier model, no SWE-bench). It reinforces the acceptance discipline E237 uses: accept only on held-out data. |
| **DGM — Darwin Gödel Machine** (Zhang, Hu, Lu, Lange, Clune; arXiv:2505.22954; ICLR 2026) | Archive of self-modifying coding agents; SWE-bench **20.0% → 50.0%**, Polyglot **14.2% → 30.7%**; beats no-self-improvement and no-open-ended baselines; safety sandboxing + human oversight. | The archive/parent-selection policy is fixed and human-designed; ~$22k for one SWE-bench run; reviewers note possible task overfitting and missing compute-matched baselines. | E236 c8 is testing DGM-style archive vs greedy lineage. E237's contribution is orthogonal: durable, exactly-once execution under a kill fence. |
| **RSI-Env** (arXiv:2611.01736) | An open-ended environment for agent RSI: tasks designed to keep producing improvement signal. | Environment construction is authored; transfer beyond the environment is open. | Roadmap item: use an open-ended environment rather than a fixed curriculum. |
| **RSIGym** (arXiv:2610.10310) | Flexible RSI environment with budgeted runs, trajectories and logs; selected systems reportedly raise SWE-bench Verified **17.67% → 50.33%** and AIME **31.67% → 97.78%**. | "Improves a target in one budgeted run" is not the same as compounding across generations; selection effects possible. | E237 adopts the trajectory/logging requirement (durable journal) but not the benchmark claims. |
| **RSIAgent** (arXiv:2609.15364) | Broad-then-deep autonomous exploration turns experience into reusable skills without weight updates. | Reuse quality and cross-domain transfer remain open. | Matches E237's "persist the procedure, not the weights" design. |
| **SwarmRSI** (arXiv:2610.20431) | Evolves a scientific agent swarm with feedback-guided mutation; reported as an E4-tier RSI study by the 2026 audit paper. | Swarm-level selection and cost; independent replication absent. | E79/E110 already found collective **speed** gains but **no quality** gain; E237 does not claim a swarm advantage. |
| **DiscoveryRSI** (arXiv:2610.23839) | RSI applied to hypothesis generation in four life-science domains: quality **4.86 → 5.39** after two rounds; 6.3% of hypotheses correspond to post-cutoff research vs GPT-6 2.5% and Claude Opus 5 2.3% (author-reported). | Domain-specific; "correspondence" is not causal validation; no external audit. | Roadmap: hypothesis generation is a distinct capability; E157/E144 are CAIN's constructed attempts and are mixed/negative. |
| **MetaSkill-Evolve** (arXiv:2607.05297) | Two-timescale evolution of task skill **and** the meta-skill that improves it, with a frozen backbone; held-out gains +23.54 / +16.09 / +1.92 points on OfficeQA / SealQA / ALFWorld. | Benchmarks are agentic QA; the meta-level is still authored; no independent replication. | Closest public analogue to E237's "improve the improvement process" objective. CAIN's E172 is a bounded positive; E163/E164 show the selection signal does **not** transfer across families. |

## B. Evaluation and failure evidence

| Work | Finding | Consequence for CAIN |
|---|---|---|
| **Auditing the Product, Not the Recursion** (arXiv:2610.27610) | A 2026 audit framework grades RSI studies by evidence tier; many claims rest on product gains, not on recursion. | E237 separates **engineering** (runtime durability) from **scientific** (RSI) claims and refuses to merge them. |
| **Do Self-Evolving Agents Forget?** (DREAM Lab, UIUC, 2026) | Self-evolving agents often erode earlier capabilities; archives and hidden evaluations are ways to avoid losing ground. | E237 measures capability **after restart** and finds it unchanged; it does **not** claim retention across families. E236 is the retention test. |
| **Self-Evolving Agents survey** (2026) | "Proposing a change is cheap; the tests before merge decide where the system goes." | E237's gate is the durable commit + fence + independent verifier, not a narrative claim. |
| **Weco, 4 Levels of RSI** (2026) | RSI graded on a falsifiable ladder (delegation → net positive → ignition → inflection). | CAIN's public position: bounded positives at the lower rungs; no ignition claim. |

## C. What CAIN-42 can reproduce vs what it cannot

**Can reproduce now (bounded, constructed):**
- Acceptance-only-on-held-out discipline (E201/E202/E203, E237).
- Bounded library compounding at equal search (E202) and its failure to repeat per-step (E203).
- A crash-safe, exactly-once governed runtime (E237).
- Durable evidence with a standalone verifier and tamper suite.

**Cannot reproduce without new resources (BLOCKED):**
- Frontier-model harness rewriting (AIDE²/DGM): no authorized model budget, no SWE-bench/ Polyglot access.
- RSI-Env / RSIGym / SwarmRSI environments and their benchmarks.
- DiscoveryRSI's life-science evaluation and post-cutoff correspondence measurement.
- External audit or independent reviewer.

**Highest-value questions CAIN should investigate next:**
1. Does the E237 durable runtime make a **multi-generation** campaign cheaper or more reliable at equal budget? (Persistence → productivity.)
2. Does a preserved library reduce the cost of the **next family's** acquisition at equal search, with archive vs greedy lineage? (E236's question; E237 provides the crash-safe substrate.)
3. Can the **selection signal** be made to predict cross-family performance? E163/E164 say no for the current signal; this is the central RSI bottleneck.
4. Can the twelve subsystems share one typed state and one evidence spine (E233 says they are co-located, not integrated)?

## D. Citation list

1. Srikanth, Zhao, Xu, Wu, Jiang. *Recursive self-improvement of AI research agents.* arXiv:2609.26457, 2026.
2. Zhang, Hu, Lu, Lange, Clune. *Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents.* arXiv:2505.22954; ICLR 2026.
3. *RSI-Env: An Open-Ended Environment for Recursive Self-Improvement of Agents.* arXiv:2611.01736, 2026.
4. Meng et al. *RSIGym: A Flexible Environment for Recursive Self-Improvement.* arXiv:2610.10310, 2026.
5. Zhu et al. *RSIAgent: Autonomous Exploration for Recursive Self-improvement in New Environments.* arXiv:2609.15364, 2026.
6. Meng, Zhang, Papakostas, Cao. *SwarmRSI: Recursive Self-Improvement through Evolving Scientific Agent Swarm.* arXiv:2610.20431, 2026.
7. *DiscoveryRSI: Recursively Learning to Discover Valuable Hypotheses.* arXiv:2610.23839, 2026.
8. Wang et al. *MetaSkill-Evolve: Recursive Self-Improvement of LLM Agents via Two-Timescale Meta-Skill Evolution.* arXiv:2607.05297, 2026.
9. *Auditing the Product, Not the Recursion: The Evaluation Evidence Behind Recursive Self-Improvement Claims.* arXiv:2610.27610, 2026.
10. DREAM Lab, UIUC. *Does Recursive Self-Improvement Make AI Agents Forget?* 2026.
11. Weco AI. *4 Levels of Recursive Self-Improvement.* 2026.

**Caveat:** the external numbers are author-reported; CAIN has not run these systems and makes no comparison claim.
