# E397-M — The Scope You Cannot Enforce Is a Promise

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: CLIENT_ENFORCED_SCOPE_SUPPORTED**

A signed grant + a client check turns scope into a control: the honest view is accepted 40/40,
a server that over-serves is refused 40/40, an under-serve is refused 40/40, and wrong-subject, expired and
forged grants are refused 40/40 each. The malicious server did send the payload in 40 views; the
client accepted 0. 0 model calls.

Limits: constructed records; the client must know its own scope; rejection is detection, not prevention;
external reviewer NOT OBTAINED.
