# E395-M — Field-Level Selective Disclosure

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: FIELD_LEVEL_DISCLOSURE_SUPPORTED**

240 scoped views over 60 signed records: **60/60** full views and **240/240** views
verify, **0** hidden fields or values leaked, a forged field is rejected (**True**), and a
hidden payload is absent from a restricted view (**True**). A reader recomputes the signed field root
from the fields it is allowed to see. 0 model calls.

Limits: constructed records; proofs cover visible fields only; scope enforcement is a server-side filter;
external reviewer NOT OBTAINED.
