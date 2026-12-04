# E332 — Next plan

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**The question E332 leaves open:** how small can the certificate be and still be sound? The
observation table is a sufficient certificate, not a minimal one. A minimum-size certificate is a
combinatorial problem over distinguishing suffixes: which rows are jointly necessary to exclude
every other DFA of the same state bound?

Next, in order:

1. **Minimum certificate.** Solve the exact set-cover-style problem over distinguishing rows on
   stored traces, and measure the gap between the observation table and the minimum. This is the
   sequential analogue of the minimal certificate in E306.
2. **Adversarially chosen decoys.** Replace the designed one-transition edit with a search for the
   decoy that maximizes the certificate size, or minimizes the chance a spot audit hits.
3. **Compositional systems.** Two interacting machines, where a local certificate may not pin the
   global behaviour.
4. **A verifier outside the panel.** The honest-anchor assumption is the remaining dependency; the
   next study should model anchor correlation, as E311 did for propositional certificates.

Not yet: a deployed verifier, an external reviewer, or a claim of general intelligence.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
