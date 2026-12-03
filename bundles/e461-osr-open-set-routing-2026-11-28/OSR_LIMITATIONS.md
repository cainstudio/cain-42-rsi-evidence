# OSR Limitations

- Constructed microcosm: four known exact-DNF families and one unseen six-term family.
- A task outcome is a deterministic competence draw from the committed salt; the study measures routing, not solver quality.
- Deterministic agents with a declared competence matrix; not LLM agents; competence is not learned.
- A3's retirement and the A6/A7 roster change are designed; the newcomer's identity is recoverable only by probing.
- The UCB constant, the 12-probe admission round, the 8-of-12 bar and the 3-refusal limit are fixed design parameters.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- The auditor re-derives the competence draws, both phases, all six policies, the admission probes,
  the retirement refusals, the recalibration, every per-family total and every hypothesis from the
  revealed salts; it also verifies every exported memory entry's SHA-256 link and Ed25519 signature
  against seed-derived public keys.
- A 12-probe estimate cannot separate a 0.45 backup from a 0.30 generalist reliably: salt 1 chose the
  weaker backup, salt 2 the stronger one. This is an observed cost, disclosed as exploratory (D3).
- A cold re-learning colony is a strong control; OPEN is non-inferior on both salts here and clearly
  better than the closed-world and claim-trusting baselines, but the margin over COLD is not the claim.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
