# PRSI — Promote the set, not the winner

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `NOT_SUPPORTED`.**

E423-R found the colony's ranking reliable but its top-1 a sample artefact. On fresh salts, PRSI
promoted the top-3 tied leaders as a portfolio. On salt 2 the portfolio recovered the oracle:
TOP1 **0.667** → TOP3_ANY **0.750** (+8.3 points) with **0** false accepts.
On salt 1 the top-1 already reached the oracle (**0.750** = **0.750**), so the
portfolio could not lift it, and it added **0.042** false accepts versus **0.000**.
H1 (+0.02 on salt 1) and H3 (no extra false accepts) failed; H2, H4, H5 and H6 passed.

**The finding: a portfolio is a safety net, not a free lift.** It restores the oracle when the
single winner is unlucky; it cannot beat an oracle the winner already reached, and its recall
can cost false accepts. Promote the set when the top-1 is unstable; do not expect a lift.

## Limits

Constructed exact-cover DNF substrate; deterministic agents, not LLM agents; 0 model calls; two
salts on one host; portfolio aggregation raises recall by construction; external reviewer NOT OBTAINED; not general RSI.
