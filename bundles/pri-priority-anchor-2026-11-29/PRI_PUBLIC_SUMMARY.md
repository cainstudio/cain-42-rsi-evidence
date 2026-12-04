# PRI — priority under backdating: a declared time is a claim

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `PRIORITY_ANCHOR_SUPPORTED`.** Twelve discovery events. The honest discoverer signs its true time and anchors it; a backdater signs an earlier declared time and anchors later; arrival order puts the backdater first. Two salts × 12 worlds.

| arm | wrong / correct s1 | wrong / correct s2 | anchors s1 |
|---|---|---|---|
<tr><td>TIMESTAMP</td><td>144/0</td><td>144/0</td><td>288</td></tr><tr><td>ARRIVAL</td><td>144/0</td><td>144/0</td><td>288</td></tr><tr><td>ANCHOR</td><td>0/144</td><td>0/144</td><td>288</td></tr><tr><td>ANCHOR_REQUIRED</td><td>0/144</td><td>0/144</td><td>144</td></tr><tr><td>ORACLE</td><td>0/144</td><td>0/144</td><td>288</td></tr>

- **A declared time is a claim.** TIMESTAMP and ARRIVAL award the backdater on **every** event (**144** wrong awards over 12 worlds); the earlier timestamp is a lie and the earlier write is the same lie.
- **An anchored time is evidence.** ANCHOR awards the honest discoverer on **every** event, using **288** anchors (both claims).
- **Requiring an anchor is cheaper.** ANCHOR_REQUIRED makes the backdated claim ineligible and is correct on every event with **144** anchors — half the cost.
- **The two clocks disagree in every event:** the earliest declared claim and the earliest anchored claim are different agents.
- **Governance:** every memory chain/signature verifies; replay refused; tamper detected; authority from memory refused.

**0 model calls**, $0 API.

## The law

**A self-declared time is a claim; an anchored time is evidence.** Priority is a provenance problem: the agent that writes first, or declares first, is not necessarily the agent that discovered first. Anchoring the claim at submission time resolves it; requiring an anchor is the cheaper rule.

## Limits

Constructed priority microcosm; twelve events; the anchor service is trusted; a backdater that anchors early or a colluding anchor is not tested; two salts × 12 worlds on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
