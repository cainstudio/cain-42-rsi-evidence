# ASCENT-X — primitive and representation contracts

## mech_ttable(k)
fit(X: uint8[n,d], y: int8[n], k: int) -> {cols: tuple[int], table: int8[2^k], k: int}
predict(model, X) -> int8[n]
Exact on any target that is a function of the chosen k columns; deterministic; no I/O, network,
subprocess or file access. Cost: C(d,k) column subsets.

## mech_maj3
fit(X, y) -> {cols: tuple[int;3], invert: bool}
predict(model, X) -> int8[n]
Majority(a,b,c) or its complement. Monotone; not a 2-bit tree, a 3-bit AND or a 3-bit OR.

## mech_deep(n)
fit(ops: tuple[str], X, y) -> {program: tuple, predictors: list}
predict(model, X) -> int8[n]
Depth-n residual composition p1 XOR ... XOR pn. A representation operator, not a base learner.
