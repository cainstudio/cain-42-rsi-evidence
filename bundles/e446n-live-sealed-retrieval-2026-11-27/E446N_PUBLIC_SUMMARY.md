# E446-N — Live sealed decisions through the Byzantine retrieval pipeline

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `LIVE_SEALED_RETRIEVAL_SUPPORTED`.** This is an **integration** study, not a simulator. Six decisions were
requested from the live **cainstudio.online** gateway; each carries an OMEGA SEAL; each seal was
checked by the live public verify endpoint.

- **6/6** seals returned **VALID** and **6/6** were bound to their
  decision id (seals OMEGA-000000649, OMEGA-000000650, OMEGA-000000651, OMEGA-000000652, OMEGA-000000653, OMEGA-000000654).
- **6/6** signed records were recovered under the declared attack (one index replica
  omits two records, one store replica forges two digests) using **union + pinned SHA-256**.
- **0** forged digests were accepted.
- **6/6** seals report `authorizes=false`: the receipt records the decision, it
  does not grant authority.
- **2/2** records marked "already retrieved, invalid" were recovered by the
  decision-critical re-run (E440-N).

**What this shows:** the audit chain built in this line (union for completeness, pinned hash for
integrity, decision-critical re-run for denial) operates on **real, live, sealed gateway decisions**,
and the live seals verify. **What it does not show:** that the gateway is unbreakable, that the
attack is optimal, or that the pipeline would survive a fully Byzantine store.
