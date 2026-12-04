# CMJ — Colony Merge Join

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `COLONY_MERGE_JOIN_SUPPORTED`** (preregistered, sealed, two committed salts).

Two colonies shared one governed memory, partitioned, and extended it
independently. On rejoin the merge is a **join over recomputed behaviour**, not
a vote over names or timestamps.

| arm | records | solved | cross | search pairs |
|---|---|---|---|---|
| A_ONLY | 21 | 16/32 | 0/8 | 441 |
| B_ONLY | 21 | 16/32 | 0/8 | 441 |
| CONCAT | 43 | 32/32 | 8/8 | 1024 |
| NAME | 32 | 32/32 | 8/8 | 961 |
| LATEST | 32 | 32/32 | 8/8 | 961 |
| JOIN | 32 | 32/32 | 8/8 | 1024 |
| JOIN_TRUSTED | 32 | 24/32 | 4/8 | 1024 |
| JOIN_PRUNE | 32 | 32/32 | 8/8 | 484 |
| JOIN_TRUSTED_FAIL | 32 | 24/32 | 4/8 | 441 |
| ORACLE | 32 | 32/32 | 8/8 | 1024 |

Salt 2 reproduces every number. The cross column is the capability result:
each colony alone solves **0/8** cross-family tasks; the joined memory solves
**8/8**, the same as the union oracle.

**No verified content is lost.** JOIN keeps exactly **32**
unique verified behaviours; a naive concatenation keeps **43**
records (the shared ten and the duplicate claims are repeated).

**Order does not matter.** Six merge orders give **1**
distinct JOIN canonical hash; a name-keyed merge gives
**2**. Idempotence holds:
`merge(merge(A,B),A) = merge(A,B)`.

**Conflicts are surfaced, not overwritten.** Both colonies named a different
macro `fastpath`. JOIN keeps both under qualified names
(**1** conflict surfaced); NAME and LATEST keep one
(**0**).

**A signed lie is rejected by recomputation, not by its signature.** Colony B
admitted one trusted import that claimed a true macro's behaviour and stored
different operations. The trusted merge keeps it and loses
**4/8** cross tasks; JOIN
rejects it, keeps all **8/8**, and the poisoned record is absent from the joined
memory.

**Verified negative knowledge prunes without losing capability.** The joined
search space falls from **1024** to
**484** pairs at the same
**32/32**; trusting one false failure claim instead
drops the result to **24/32**.

**0 model calls, $0 API.** External reviewer **NOT OBTAINED**.
