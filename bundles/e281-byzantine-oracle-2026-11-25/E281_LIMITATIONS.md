# E281 limitations

- Constructed exact-length DNF worlds (8 features, 3 terms x 3 literals, one negation); not an external benchmark.
- The same team wrote the worlds, the oracle panels, the learner and the verifier.
- The random liar set is hash-selected, not an optimal adversary; the targeted liar covers boundary rows only.
- The independent audit oracle E is honest by construction. In a real deployment an oracle outside the panel may
  not exist; without one, a colluding majority cannot be detected by this method.
- Labels are the untrusted input. No tool execution, no network, no physical effect.
- Active identification is label-efficient but its 21/24 verified rate is below random labelling's 24/24; the extra
  labels buy coverage. Both are reported.
- 0 model calls, 0 API spend, 0 weights trained; no neural component.
- External reviewer NOT OBTAINED; no third-party audit; no SOC 2; self-generated evidence key (integrity, not identity).
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
