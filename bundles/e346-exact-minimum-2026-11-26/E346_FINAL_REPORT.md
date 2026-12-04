# E346 — Final report: Exact Minimum Class Certificates for Propositional Rules

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: EXACT_MINIMUM_CLASS_CERTIFICATE_SUPPORTED.** E343's class certificates were sound but greedy. E346
computes the exact minimum over the same exhaustively enumerated classes by a cutting-plane integer
program, proves optimality when the solution covers every rule, and measures the LP integrality gap.

| quantity | result |
|---|---|
| instances (2 salts x 6 worlds x 2 conditions) | **24** |
| declared class K=2 / K=3 | **6,232** / **219,144** rules |
| exact certificates leaving a wrong rule | **0** |
| optimality proven inside the 75 s box | **24/24** (100%) |
| mean rows: single greedy / best-of-5 / exact | **7.167** / **6.375** / **6.083** |
| best-of-5 greedy strictly suboptimal | **4/24** (16.7%), max **3** rows, mean **0.292** |
| single greedy strictly suboptimal | **16/24** |
| LP bound valid (ceil(LP) <= exact) | **24/24** |
| integrality gap: mean / max | **0.75** / **2** rows |
| K=2 / K=3 mean exact rows | **5.083** / **7.083** |
| exact solver time: mean / max | **8.4 s** / **51.6 s** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_exact_sound | **SUPPORTED** | every exact certificate covers every wrong rule of the declared class |
| H2_exact_never_worse | **SUPPORTED** | the exact optimum is no larger than the best-of-5 greedy certificate in every instance |
| H3_optimality_proven | **SUPPORTED** | optimality is proven by covering-separation termination inside the 75 s box in >=22/24 instances |
| H4_lp_lower_bound | **SUPPORTED** | ceil(LP) <= exact in every instance, mean integrality gap <=1.5 rows and max <=3 |
| H5_replication | **SUPPORTED** | H1, H2, H3 and H4 hold on the replication salt |
| H6_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The exact optimum is sound and reachable.** All 24 exact certificates cover every
   wrong rule of the declared class, and optimality was proven in **24/24**
   instances by covering-separation termination inside the 75 s box.
2. **Best-of-5 greedy is close but not always optimal.** It was strictly larger in
   **4/24** instances (max **3** rows, mean
   **0.292**); a single greedy is worse, strictly larger in
   **16/24**. Restarts matter.
3. **The LP relaxation is a valid lower bound but not tight.** ceil(LP) never exceeded the exact
   optimum (24/24), with a mean integrality gap of
   **0.75** rows and a maximum of **2**.
4. **Exactness is cheap at this scale.** The mean exact solve was **8.4 s**
   on one host, maximum **51.6 s**.
5. **Replication** repeats H1–H4 on the second salt.

## What this does not show

Constructed exact-length DNF worlds; two exhaustive classes; the exact certificate is a cutting-plane
integer program, so optimality is a solver result, not a hand proof. Unproven instances would remain
valid upper bounds (none remained here). HiGHS behaviour can vary by host and version. LP
integrality gaps are a property of these instances, not a general theorem. Rows are a design cost, not
money or latency. One host, 0 model calls, engine source withheld, external reviewer **NOT OBTAINED**;
the standalone verifier recomputes every summary and the verdict from the raw rows (record-level).

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 instances
with the exact row sets, the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
