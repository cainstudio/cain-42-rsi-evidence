# E454-N — The vote-to-action binding

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `VOTE_ACTION_BINDING_SUPPORTED`.** E452-N sealed the colony's vote; E446-N sealed the action. E454-N binds
them into **one signed receipt**: who voted, what they voted, what the colony decided, and the exact
live decision/seal the decision produced.

- **8/8** live bindings verified.
- **40/40** attacks rejected: a seal from another decision,
  accept without an action, reject with an action, a flipped vote, a replay against another record.
- **8/8** bound seals report `authorizes=false`.

**The law:** a decision receipt must bind the action it produced. Without the binding, a colony can
vote one thing and act another; a third party must be able to check both the vote and the exact action
from one record.
