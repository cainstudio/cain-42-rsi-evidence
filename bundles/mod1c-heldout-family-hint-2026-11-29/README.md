# MOD-1c — does the model's primitive transfer to an unseen family?

**Verdict: `TRANSFER_NOT_SUPPORTED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

| salt | holdout MODEL | holdout RANDOM | holdout DECLARED | seen MODEL | seen DECLARED |
|---|---|---|---|---|---|
| u1 | 0.7054 | 0.7109 | 0.6920 | 0.7638 | 0.7479 |
| u2 | 0.7031 | 0.7327 | 0.7009 | 0.7875 | 0.7562 |
| u3 | 0.7054 | 0.7176 | 0.7054 | 0.7648 | 0.7583 |

The model's primitives help the families it was told about and **do not transfer** to the sixth family it never
saw. Retention on the seen families is strongly positive, so the proposals are not noise: they are *specific*.
The model learns the symptom, not the structure.

Verify: `python3 -I verify_mod1c_offline.py .`

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
