# E150 Research Plan

CAIN-42 · FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Question.** Can an autonomously improved research process find more independently verified, cost-effective
discoveries than its frozen predecessor under identical total budgets, and does the improved process become better at
finding its *own* successor?

**Object of improvement.** The research process itself: a versioned genome (proposal mix, mutation scale, gene-flip
rate, diagnosis size, successive-halving schedule, confirmation size, acceptance margin, diversity filter, parent
preservation, early abort) in `cain/cain2027/unified/e150/research.py`. Earlier evolutions improved agent configs;
none improved the proposer.

**Recursion.** Self-application. The same procedure, driven by genome R, searches genome space for R's successor, so
an improved R also searches differently: C1 = meta(G0 on G0), C2 = meta(C1 on C1), C3 = meta(C2 on C2). A direct test:
C2 (C1 improving itself) vs X2 (frozen G0 improving C1), same budget, problems and seed.

**Arms.** A = G0 frozen; B = compute-matched random genome search (same meta cap); C = autonomous meta-improver;
D = cost-aware meta-improver; plus object-level random config search. Every task-evaluation of the whole research
process is charged to a hard cap (1,200 per research run; 130,000 per meta generation).

**Endpoint.** Verified useful discoveries per fixed research budget on sealed hidden research problems (discovery =
submitted, hidden gain ≥ 0.01 with CI > 0, positive on a second fresh-seed hidden set, no identification regression).

**Design.** 160 primary problems (training family) + 48 `bool_F4` + 32 `thr` unfamiliar problems; 48-problem
replication on the replica; 48-problem mechanism ablation. Power: 0.92 for +15 points of discovery rate, 0.65 for +10,
0.27 for +5 (null false-positive 0.039). Preregistration `022afabb7607c1695265702f190a7738ad8d1bd91cb57412b16c28253a9d9e0d`.

**Order.** Preregister (this commit) → generate chains on development problems → freeze chains by hash → confirmatory
run with an `os.urandom` salt → replication (replica) → ablation → seal → publish → live verification.

**Not in scope / blocked.** Research memory, counterfactual design by the researcher, negative-result learning,
meta-calibration, adversarial self-audit, code-writing researchers; external benchmarks (AI4AI-Bench, RSIBench-Data,
SWE-bench Verified, OSWorld, PaperBench, MLE-bench) BLOCKED (no harness or credentials).
