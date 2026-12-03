# MAL-1 — mechanism acquisition

Verdict: `MECHANISM_LIBRARY_RAISES_FUNCTIONAL_DEPTH`; hypotheses 11/11.

Held-out capability by functional depth — salt 1: {'d0': 1.0278, 'd1': 1.0833, 'd2': 2.2222, 'd3': 2.2222, 'd4': 2.2222, 'd5': 2.2222, 'd6': 2.4583}. Salt 2: {'d0': 0.8056, 'd1': 1.125, 'd2': 2.1944, 'd3': 2.1944, 'd4': 2.1944, 'd5': 2.1944, 'd6': 2.5278}.

Marginal held-out gain per admission — salt 1: [0.0556, 1.1389, 0.0, 0.0, 0.0, 0.2361]. Salt 2: [0.3194, 1.0694, 0.0, 0.0, 0.0, 0.3333].

The greedy improver ends at `['abandon', 'cv', 'material']` / `['abandon', 'cv', 'material']`. Growing the declared library from three to six mechanisms raises the measured functional depth above RDL-1's bound, and at least one mechanism admitted on dev is redundant on held-out data — which is exactly why depth must be counted in verified, distinct mechanisms rather than in nested wrappers.

Depths 7..100 are identical to depth 6 by construction; they are reported as identity wrappers, not as additional capability.
