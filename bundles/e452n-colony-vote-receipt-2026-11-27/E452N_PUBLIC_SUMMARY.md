# E452-N — The colony's vote receipt

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `COLONY_VOTE_RECEIPT_SUPPORTED`.** Individual decisions are sealed (E446-N); this study seals the
**colony's own vote**. Eight records, three agents; each signs its vote over canonical JSON; the
verifier recomputes the outcome from the votes.

- **0/8** unsigned receipts accepted — votes without signatures are not a receipt.
- **8/8** signed receipts verified.
- **40/40** attacks rejected: forged signature, flipped vote,
  changed outcome, replay against another record, duplicate voter.
- Replicated on the second salt.

**The law:** a multi-agent decision needs its own receipt. Sealing the action (E446-N) does not record
who voted or why; the vote receipt binds the record, the voters, the votes and the outcome, so a third
party can check the colony's decision without the colony.
