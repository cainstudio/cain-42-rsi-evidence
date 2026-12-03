# E175 Baseline

Purpose: give CAIN-42 a harder software and mathematics suite than the document-reader line, with evidence.
- **Software:** 10 algorithmic repair problems. The buggy module and a few failing public tests are shown to a
  `claude-haiku-5-5` actor; hidden tests (not shown) decide pass/fail in a subprocess with an AST allowlist.
- **Mathematics:** 10 exact problems (spanning trees, CRT, partitions, an integral, a series, a 12×12 determinant,
  Fibonacci mod p, derangements, multiplicative order, primes below 2e6). A deterministic solver computes each
  answer; an independent method (SymPy, mpmath, brute force, or a second algorithm) verifies it.
- Environment: Python 3.14.4, SymPy 1.14.0, mpmath 1.3.0, 8 vCPU, 30 GB. API cap $2.00, key balance ~$5.6.

Limits: constructed known-answer problems; not IMO, SWE-bench, or an external benchmark. The math engine is CAIN's
code, not a model; the software actor is a small model and its failures are published. AGI: NOT ESTABLISHED ·
RSI: EXPERIMENTAL.
