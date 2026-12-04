# E350 — Regional Blindness of the Minimum Class Certificate

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: NOT_SUPPORTED**

A single broken feature channel flips every row in one region. On the minimum certificate, such a
fault hides a mean of **64,312** wrong rules (range 3,110–219,143),
and in **8/24** instances some region contains the whole
certificate, so one fault blinds the entire audit. A structural floor of **200** rules
(whole difference inside one region) is hidden for every certificate. Row-margin augmentation leaves
**764** exposed; a 25-row diversity repair cuts that to
**5,609** but a random selection of the same size does better
(**1,597**), so the greedy heuristic is dominated. Sealed **NOT_SUPPORTED**:
H1/H2/H3/H5 hold, H4/H6 missed their pre-registered repair targets.

0 model calls, $0 API, one host. Limits: constructed worlds; 16 feature regions; exposure counts rules;
greedy minimum and repair; external reviewer NOT OBTAINED.
