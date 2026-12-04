# EBL Limitations

- Constructed four-family microcosm; task success is a deterministic Bernoulli draw from the committed salt, so this measures budget allocation, not solver quality.
- Agents are deterministic and one per family, not LLM agents; the four hard/easy costs and the endowment are declared design parameters.
- The adversary (TRUST) inflates only A0's advertised surplus; other lie shapes are not tested.
- Transfers are generation-scoped; surplus cannot be banked across generations and a task not attempted in its generation is lost.
- POOL is a central-allocation reference, not a deployable policy; it is an upper bound on this budget.
- Two salts on one host; the auditor re-derives every row from the revealed salts.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

- The auditor rebuilds every family, cost and arm from the revealed salts and re-executes the whole
  campaign; it does not re-run the engine.
- `TRUST` models one lie shape: a lender that advertises more surplus than it has. Other lie shapes
  (a forged signature, a replayed transfer) are covered by the memory probes, not by an arm.
- `POOL` is a reference allocator, not a deployable policy; its equality with LEDGER is a property of
  this cost matrix, not a theorem.
- Unbacked units are attributed to the overdrawn lender's transfers pro rata; the last attempts of a
  recipient are marked unbacked. A different attribution order could move a few task outcomes.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
