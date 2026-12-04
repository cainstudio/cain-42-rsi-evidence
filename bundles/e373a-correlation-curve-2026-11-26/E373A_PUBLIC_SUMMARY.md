# E373-A — The Source-Correlation Tolerance Curve

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: NOT_SUPPORTED** (negative result, published unchanged)

The tolerance for a shared fault is **near zero**. An independent anchor repairs
**21/24 · 20/24**; a 25%
shared fault (1.25% of all rows) collapses it to **2/24 ·
5/24**; 50% is **3/24 ·
2/24**; 75% and 100% are **0/24**. **0 false accepts.** The curve is a
cliff, not a dial.

The verdict is NOT_SUPPORTED because the curve reverses by one episode at 25%→50% on p3 and the
replication clean endpoint reached 8/12 (gate 9). H1/H2/H4/H5 are supported. 240 episodes, 0 model calls.

Limits: constructed worlds; designed data coalition; one 5% fault; anchor residual independence assumed;
uniform audit; external reviewer NOT OBTAINED. Independence is not a dial; any material sharing of the
fault is fatal.
