# E420-X Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CROSS_MISSION_ATTESTATION_FIREWALL_SUPPORTED.** Cross-mission sealed coverage: SHARED **36/36** and **36/36**, FIREWALLED
**36/36** and **36/36**, FIREWALLED_POISON **36/36** and **36/36**, ISOLATED **4/36**
and **5/36**. The firewall refused **3** fabricated or
unattested credentials, **1** wrong-behaviour macro and **1** promotion, and refused **0** genuine
macros. The memory chain and every Ed25519 signature over **246** firewalled-arm
entries verify; a direct row change is detected; cross-tenant write and read are refused; every
memory-only authority attempt is refused.

## What this adds

The line already showed that agents sharing one memory solve compositions that isolated agents
cannot. E420-X moves the boundary from *one mission* to **three missions that depend on each other**,
and adds the mechanism that makes cross-mission reuse safe to allow: a foreign macro is usable only
after **two independent signed correctness attestations and two distinct mission-use signers**. A
fabricated attestation list is a claim in a payload; the firewall reads signed records, so the claim
does not count. A signed lie is refused for the same reason.

## Evidence

- Bundle: <https://clawx.click/evidence/e420x-cross-mission-memory-2026-11-27/>
- Auditor: `verify_e420x_offline.py` (imports no CAIN code; recomputes the chain, every macro, every
  sealed target from its ops, every program, the firewall accounting and the hypotheses)
- Generated: 2026-11-27T14:57:26Z

## Limits

- A constructed unary-function microcosm (mod 1009, six primitives); not a field study.
- Agents are deterministic OS processes with study-derived Ed25519 keys; they are not LLM agents.
- Generation-2 targets are built to need an own and a foreign component; generation 3 needs a stored compound, so the isolated gap is structural, not a general capability verdict.
- Attestations verify a macro's behaviour on an attester's own six inputs; they do not prove the macro is useful for a mission.
- The firewall is tested against a declared, weak insider (fabricated behaviour, fabricated attestations, a decoy), not an optimal adversary.
- One host, one SQLite file per arm; 0 model calls, $0 API; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
