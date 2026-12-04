# E420-X — Cross-mission governed memory with an earned-attestation firewall

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CROSS_MISSION_ATTESTATION_FIREWALL_SUPPORTED`.**

Three mission owners (`alpha`/M1, `beta`/M2, `gamma`/M3) and two independent attesters (`delta`,
`epsilon`) share one Ed25519-signed, SHA-256 hash-chained SQLite memory. Generation 1 solves six
two-primitive components per mission; generation 2 composes an own component with the **next
mission's** component; generation 3 composes a stored generation-2 compound with a second foreign
component. An insider (`mallory`) writes a wrong-behaviour macro, a macro with a fabricated
attestation list, a decoy and a fabricated promotion.

- Sealed (24 inputs per task, two committed salts): **SHARED 36/36 and 36/36**, **ISOLATED
  4/36 and 5/36**, **FIREWALLED 36/36 and 36/36**, **FIREWALLED_POISON 36/36 and
  36/36**.
- Firewall: **3/3 fabricated or
  unattested credentials refused**, **1/1** wrong-behaviour macro refused, promotion refused,
  library clean, **0** false refusals of genuine macros.
- Memory: **246** signed entries in the firewalled arm, chain and signatures
  valid, direct tamper detected, cross-tenant write/read refused, **3/3** memory-only authority
  attempts refused, every read hit `grants_authority=false`.
- **0 model calls**, $0 API, 0 weight updates.

## Limits

A constructed unary-function microcosm; deterministic OS-process agents, not LLM agents; generation
2 is built to need an own and a foreign component, so the isolated gap is structural; attestations
verify behaviour on an attester's own six inputs, not mission usefulness; the insider is a declared,
weak adversary; one host; external reviewer **NOT OBTAINED**; no third-party audit; not general RSI.
