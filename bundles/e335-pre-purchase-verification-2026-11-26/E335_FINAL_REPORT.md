# E335 — Final report: Verify Before You Buy

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: PRE_PURCHASE_VERIFICATION_SUPPORTED.** E334 buys four row-disjoint certificates for an accepted
anchor claim. Under a captured identifier panel that claim is a decoy, so the purchase certifies a
false rule. E335 runs an independent verification of the anchor's certificate *before* the labels
are spent.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds x 3 panels) | **72** |
| wrong anchors / correct anchors | **24** / **48** |
| unverified purchase (NONE): wrong families under two_decoy3 | **100.0%** of 24 |
| independent verifier (P2_ONE): wrong anchors accepted | **0** |
| independent verifier: false refusals of correct anchors | **0.0%** |
| five-row spot check (SPOT5): wrong anchors accepted | **4** |
| shared-lie verifier (P2_SHARED): wrong accepted | **100.0%** |
| purchase labels saved on refused wrong anchors | **1577** |
| verification rows spent | **1269** |
| net label saving | **308** (4.2%) |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_hazard | **SUPPORTED** |
| H2_full_independent_catches | **SUPPORTED** |
| H3_no_false_refusal | **SUPPORTED** |
| H4_net_label_saving | **SUPPORTED** |
| H5_partial_unsound | **SUPPORTED** |
| H6_shared_verifier_fails | **SUPPORTED** |
| H7_replication | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **The hazard is total, not occasional.** Under the captured two_decoy3 panel the unverified
   purchase (E334's behaviour) bought a family for the wrong rule in **100%**
   of its 24 cells. A certificate family is a proof of internal consistency, not of truth.
2. **One independent panel is enough to catch it.** P2_ONE (two truthful oracles, one independent
   liar) accepted **0** wrong anchors and refused
   **24/24**.
3. **Correct anchors are not refused.** P2_ONE refused **0.0%**
   of 48 correct anchors.
4. **The check pays for itself.** It saved **1577** fresh purchase labels on the
   refused wrong anchors for **1269** verification rows — a net saving of
   **308** labels (4.2% of the unverified total).
5. **Partial verification is unsound.** A five-row spot check accepted **4**
   wrong anchors; sample coverage is a bet, not a proof.
6. **A verifier that shares the lie confirms it.** P2_SHARED (two liars repeating the identifier's
   exact lie set) accepted **100%** of the wrong anchors. Independence,
   not the presence of a second panel, is what makes the check work.
7. **Replication** repeats the hazard, detection, zero false refusals and net saving on the second
   committed salt (net 124 labels).

## The practical rule

Verify the anchor through an **independent** panel, over the **whole** certificate, **before**
buying anything. A shared verifier, a spot check, or a purchase-then-audit order all waste the
labels or certify the decoy.

## What this does not show

The worlds are constructed exact-length DNF instances; the learner, certificate and purchase
engines are the published E306/E334 engines, pinned by SHA-256. The truthful oracle and the
independent liar are modelled by flip masks, not deployed. The purchase is computed once per cell
and discarded on refusal. Label counts are a design cost, not money or latency. One host, 0 model
calls, external reviewer NOT OBTAINED, engine source withheld; the verifier recomputes every
hypothesis from the raw cells.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 72 cells,
the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
