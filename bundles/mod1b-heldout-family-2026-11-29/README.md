# MOD-1b — does the model's primitive transfer to an unseen family?

**Verdict: `TRANSFER_NOT_SUPPORTED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

| salt | holdout MODEL | holdout RANDOM | holdout DECLARED | seen MODEL | seen DECLARED |
|---|---|---|---|---|---|
| t1 | 0.6953 | 0.7305 | 0.7143 | 0.8021 | 0.7667 |
| t2 | 0.7031 | 0.7076 | 0.6920 | 0.8250 | 0.7625 |
| t3 | 0.6914 | 0.7081 | 0.7054 | 0.8281 | 0.7542 |

The model's primitives help the families it was told about and **do not transfer** to the sixth family it never
saw. Retention on the seen families is strongly positive, so the proposals are not noise: they are *specific*.
The model learns the symptom, not the structure.

Verify: `python3 -I verify_mod1b_offline.py .`

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
