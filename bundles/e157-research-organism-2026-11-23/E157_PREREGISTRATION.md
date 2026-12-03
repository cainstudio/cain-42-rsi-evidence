# E157 preregistration — frozen 2026-11-23T14:02:50Z

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

- source commit: `e432fd2272689207b96d975eb2b0b64a260e56e7` (dirty=True)
- frozen code SHA-256: `4f036e130da746381aa0c134d0cb7fd89157735d9cd24a61bf03ea5d722566ee`
- preregistration SHA-256: `e9528bac1ec9a97a5b55f9f7d7e45bd5745a7d6b063b4ab6c0f560d5daae472f`
- salt commitment: `95a9dffb20c0790e66ad473a24a972d6323ac84b30d8fb3b972611ba64287217` (salt hidden, 0600)
- model: `claude-haiku-5-5`, cap $2.00

## Hypotheses

### H1
Evidence-guided (or model-prior) research-direction selection produces a higher mean held-out capability gain than random selection at equal budget.

- Primary outcome: mean hidden gain per trial (balanced accuracy)
- Null: guided <= random
- Treatment / control: sweep / model_prior / contextual / random
- n: 150
- Test: one-sided paired Student t; correction: Holm over the five guided-vs-random comparisons; threshold: 0.025 after Holm; replication: mixed model

### H2
Evidence-guided selection raises the rate of validated improvements at equal budget.

- Primary outcome: validated improvement rate (hidden gain > 0.01)
- Null: guided rate <= random rate
- Treatment / control: sweep / random
- n: 150
- Test: exact McNemar (one-sided); correction: Holm over guided arms; threshold: 0.05; replication: mixed model

### H3
The first accepted successor (G1) beats the frozen G0 research procedure on held-out tasks.

- Primary outcome: mean hidden gain
- Null: G1 <= G0
- Treatment / control: G1 = sweep / G0 = random
- n: 150
- Test: paired t; correction: Holm over G1/G2/G3; threshold: 0.05; replication: fresh seed

### H4
The G1 gain generalizes to task families not used in development.

- Primary outcome: mean hidden gain on parity4, majority, noisy_conj
- Null: G1 <= G0
- Treatment / control: G1 / G0
- n: 120
- Test: paired t; correction: Holm over three unseen families; threshold: 0.05; replication: fresh seed

### H5
Persistent scientific memory improves future research performance over no memory.

- Primary outcome: mean hidden gain
- Null: M4/M5 <= M0
- Treatment / control: M2..M5 with memory_safe / M0_none
- n: 120
- Test: paired t; correction: Holm over M variants; threshold: 0.05; replication: fresh family

### H6
Context/causal memory beats ordinary recent retrieval under controlled conditions.

- Primary outcome: mean hidden gain
- Null: M3/M5 <= M1
- Treatment / control: M3_causal, M5_adaptive / M1_recent
- n: 120
- Test: paired t; correction: Holm; threshold: 0.05; replication: fresh family

### H7
Operator priors learned in one domain improve a different domain beyond scratch and compute-matched controls.

- Primary outcome: mean hidden gain on target families
- Null: transfer <= scratch
- Treatment / control: frozen source prior / scratch contextual; random prior; extra-search
- n: 120
- Test: paired t; correction: Holm over three controls; threshold: 0.05; replication: fresh seed

### H8
A multi-process specialist workforce beats the strongest single worker at equal total budget.

- Primary outcome: mean hidden gain
- Null: collective <= best single
- Treatment / control: 3 workers + shared memory + auditor / single sweep with equal total budget
- n: 120
- Test: paired t; correction: Holm; threshold: 0.05; replication: fresh seed

### H9
Dynamic routing (adaptive) preserves capability while using no more budget than a fixed sweep.

- Primary outcome: mean hidden gain and fits per valid improvement
- Null: adaptive worse or more expensive
- Treatment / control: adaptive / sweep
- n: 150
- Test: paired t + cost ratio; correction: Holm; threshold: 0.05; replication: fresh seed

### H10
Later successor generations outperform the frozen baseline.

- Primary outcome: mean hidden gain
- Null: Gk <= G0
- Treatment / control: G2 = early, G3 = early+failure memory / G0
- n: 150
- Test: paired t; correction: Holm over G2/G3; threshold: 0.05; replication: fresh seed

### H11
A successor improves the research process itself (improvement yield), not only its final answers.

- Primary outcome: validated improvements per 100 candidate evaluations and fits per valid improvement
- Null: G2 no better than G1
- Treatment / control: G2 / G1
- n: 150
- Test: McNemar + non-inferiority; correction: Holm; threshold: 0.05; replication: fresh seed

### H12
The primary result replicates on a fresh independent salt.

- Primary outcome: mean hidden gain difference
- Null: replication difference <= 0
- Treatment / control: sweep / random
- n: 150
- Test: paired t; correction: none (single test); threshold: 0.05; replication: second salt

### H13
Accepted generations preserve previously acquired capabilities within the preregistered margin.

- Primary outcome: retention suite balanced accuracy
- Null: Gk < G0 - 0.01
- Treatment / control: G1/G2/G3 / G0
- n: 180
- Test: non-inferiority (one-sided 95% lower bound > -0.01); correction: Holm over generations; threshold: margin -0.01; replication: fresh seed

### H14
Research efficiency improves under an equalized resource budget.

- Primary outcome: fits per validated improvement
- Null: G2 >= G1
- Treatment / control: G2 = early / G1 = sweep
- n: 150
- Test: bootstrap ratio + non-inferiority; correction: Holm; threshold: ratio < 1.0; replication: fresh seed

### H15
Long-horizon operation preserves research state and evidence integrity.

- Primary outcome: completed tasks, duplicate effects, chain verification, kill-switch effects
- Null: any integrity failure
- Treatment / control: durable queue with kills/restarts / pre-run state
- n: 1
- Test: deterministic audit, repeated twice; not a statistical test; correction: none; threshold: zero failures; replication: second short run

### H16
The organism identifies and corrects an actual weakness in its own research machinery.

- Primary outcome: the diagnosed defect and the corrected policy's held-out behaviour
- Null: no defect or correction not non-inferior
- Treatment / control: failure_aware corrected policy / the diagnosed defective policy
- n: 150
- Test: paired t + cost ratio; correction: Holm; threshold: 0.05; replication: fresh seed

## Honest limits

- constructed domains built by the same team that wrote the evaluator
- operator library is human-designed; no model wrote accepted procedure source
- one local host; no external reviewer; no third-party audit
- self-generated evidence key (integrity, not identity)
- no GPU models, no neural weights, no remote model calls in the research loop
- the public-data check is not a novel scientific discovery
