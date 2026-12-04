# E333 — Public summary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Cheaper is not sounder. Transition closure is the ingredient that makes a small certificate safe.**

E332's observation-table certificate was sound but not minimal. E333 built two canonical smaller
certificates from the accepted rule: a **state-only** characterizing set (access strings ×
distinguishing suffixes) and its **transition-closed** form (plus every `access.a.w` row).

The state-only set is the smallest — **9.917 rows** — and it **accepted
21 of 24** coherent wrong rules. The transition-closed set is
**22.167 rows**, rejected **every** decoy (24/24) with
**0 false accepts**, and is smaller than the observation table
(31.5 rows) and far smaller than the full trace (308.389 rows).

A one-row certificate fitted to the decoy it was tested on rejected it every time and rejected only
**2/12** different held-out decoys: certificates do not
generalise from the adversary you saw.

Preregistered verdict: **TRANSITION_CLOSURE_CERTIFICATE_SUPPORTED**. 72 runs, 0 model calls, $0 API.
Signed bundle, standalone verifier and tamper suite are linked from `/e333.html`.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
