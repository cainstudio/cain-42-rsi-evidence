# E396-R — Replicated Apply + Custodian-Attested Erasure

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `REPLICATED_APPLY_CUSTODIAN_SUPPORTED`.**

Each entry is applied to **four replica logs only after** the quorum commits its digest; a failed apply
aborts the whole write. Each per-record key is held by a **custodian** software service: destruction
requires a signed owner request and returns a verifiable, hash-chained attestation.

| measure | value |
|---|---|
| replicas | **4/4 identical heads**, **16** entries applied |
| failure | one replica fails → write refused, all heads unchanged |
| destruction | **CUSTODIAN_KEY_DESTROYED**, attestation verifies, retained key unwraps |
| bad request | **CUSTODIAN_REFUSED_BAD_REQUEST** |
| auditor | clean **11/11 checks passed**, tampered **8/11 checks passed** (rejected) |
| model calls | **0** |
