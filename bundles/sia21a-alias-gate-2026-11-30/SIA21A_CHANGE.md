# SIA-21A change

`keystone/guard.py` now builds a syntactic import-alias table and resolves each call to its canonical dotted name before the dangerous-call check. It also recognises `builtins.eval/exec/compile/__import__` and handles `pathlib.Path.open(mode)` as a first-argument mode.

The repair is static: it never executes the fixed file. The pre-repair source is withheld; its SHA-256 is committed in `SIA21A_ENGINE_FREEZE.json` and `SIA21A_PREREGISTRATION.json`.
