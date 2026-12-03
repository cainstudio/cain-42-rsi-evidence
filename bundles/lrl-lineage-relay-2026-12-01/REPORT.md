# LRL-1 - the lineage relay

Verdict: `CROSS_LINEAGE_RELAY_SUPPORTED`; hypotheses 12/12.

Chain reached - salt 1: ISOLATED 1, NOINHERIT 1, RELAY 3, POISON 1 (SPEC_MISMATCH). Salt 2: 1, 1, 3, 1 (SPEC_MISMATCH).

Lineage A discovers alpha. The record carries the program and its specification. Lineage B re-executes the program against the specification before adopting it, then discovers beta, which requires alpha. A re-executes beta and discovers gamma. Without the record the chain stops at alpha; with a corrupted program it stops at alpha with a typed refusal.
