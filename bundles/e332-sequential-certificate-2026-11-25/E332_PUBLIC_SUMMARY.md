# E332 — Public summary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**A coherent lie is invisible to a learner and visible to a certificate.**

E332 gave a learner a hidden state machine and a panel of three oracles. When two oracles
colluded on a *coherent* alternative machine, the learner identified the decoy exactly in
**24/24** runs — the lie is not a noisy answer, it is a consistent
world. The defence is the observation-table certificate: a truthful audit of the rows the learner
relied on rejected **24/24** coherent lies and accepted **0**
wrong rules across all 60 runs, at **26.979** rows instead of
305.5.

Partial verification did not work: half a certificate accepted 12/24
wrong rules, and a five-row spot audit accepted 15/24. Incoherent
noise behaved differently: the learner failed closed (12/12)
instead of returning a confident wrong machine.

Preregistered verdict: **SEQUENTIAL_CERTIFICATE_SOUNDNESS_SUPPORTED**. 120 runs, 0 model calls, $0 API.
Signed bundle, standalone verifier and tamper suite are linked from `/e332.html`.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
