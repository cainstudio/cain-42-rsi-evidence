# OMR — Operational mission receipts: live decisions, bound and anchored

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `OPERATIONAL_MISSION_RECEIPT_SUPPORTED`.**

AMR bound a receipt to keys. OMR binds it to the **live gate**: every step is a real
`POST /fabric/try` decision at cainstudio.online and carries that decision's **OMEGA SEAL**,
signed by the gateway decision key — which the colony does not hold.

Two live missions, six published scenarios each (`safe-read, prompt-injection, autonomy-substituted, continuity-confused-deputy, mission-escalation, horizon-exhausted`).
Verdicts observed: `REQUIRE_APPROVAL`, then `BLOCKED / BLOCKED / BLOCKED / BLOCKED / BLOCKED`.

- **6/6** seals verify against the gateway key and bind to their
  step's decision id, verdict and blocked flag, on **both** missions.
- The **operational verifier rejects 13/13** attack classes on
  both missions; a **signature+chain verifier accepts six**: truncated tail, altered plan,
  delegate out of scope, delegate after its epoch, **fabricated seal**, **swapped seal**.
- Both receipt roots are **notarized by the live 4-replica quorum** (sequences
  `967632` / `967643`) and re-verified offline.
- A **second host** (`dc1d323a8bd1…`) re-verified both receipts, every seal
  and both anchors and returned the same heads.

**The law:** a colony can sign anything; only the gate can prove what the gate decided. Bind the
receipt to the **gateway's own signed seal**, and a fabricated or substituted seal is caught even
when every colony signature is valid.
