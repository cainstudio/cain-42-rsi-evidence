# RCP — the run passport: what a receipt binds

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `RUN_PASSPORT_SUPPORTED`.** DST made a run id distinct; it did not say who owns it.
RCP removes that assumption: an operator takes four lucky runs and presents them under **R roots**.

| regime | R=8 | R=16 | R=32 | R=64 | R=128 |
|---|---|---|---|---|---|
| ID_ONLY capture (s1) | 100% | 100% | 100% | 100% | 100% |
| UNBOUND capture (s1) | 0% | 35% | 100% | 100% | 100% |
| BOUND capture (s1) | 0% | 35% | 100% | 100% | 100% |
| runs paid | 4 / 32 | 4 / 64 | 4 / 128 | 4 / 256 | 4 / 512 |


- **An id-only receipt is a passport at zero cost:** 384 declared ids capture **100% / 100%** at one root for **one run**.
- **An unbound receipt is a passport too:** four runs re-homed across **32 roots** capture **100% / 100%** for **four runs**.
- **A bound receipt is a lock:** at the same 32 roots it needs **128** runs — **32×** the unbound cost for the same votes.
- **The passport divides the price by R.** Votes are **4R** either way; the unbound cost is constant at four runs, the bound cost is **4R**.
- **The limit:** at 128 roots the bound receipt still captures (**100% / 100%**) for 512 runs. Binding prices capture; it does not prevent it.

**0 model calls**, $0 API, two committed salts, three receipt strengths, six root counts, 40 worlds each.

## The law

**A receipt bound to a run is a passport; a receipt bound to a root is a lock.** The price of a vote is
the number of distinct runs, **and the root each is bound to**. An unbound receipt lets one run vote in
every root it enters, so its price is divided by the number of roots. A bound receipt charges one run
per vote — the honest price — but a rich operator can still pay it.

## Limits

Constructed microcosm; deterministic draws; re-homing is modelled by presenting the same run id under
many roots; a real receipt must bind run, digest, root, host and process; roots and receipts are
declared and pinned out of band; 40 worlds on one host; **not general RSI**; external reviewer
**NOT OBTAINED**.
