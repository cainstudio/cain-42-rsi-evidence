# CIC-3 — the third generation inherits the composition and re-binds it

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `THIRD_GENERATION_INHERITANCE_SUPPORTED`** · **8/8 gates** · external review NOT OBTAINED · 0 model calls

Cells are **salt A / salt B**.

| family | column 1 | column 2 | column 3 |
|---|---|---|---|
<tr><td>F0_LINEAR</td><td>0.9097 / 0.9003</td><td>0.9914 / 1.0000</td><td>1.0000 / 0.9978</td></tr><tr><td>F1_PARITY</td><td>0.4956 / 0.5075</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td></tr><tr><td>F2_TREE</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td></tr><tr><td>F3_COMPOSITE</td><td>0.5000 / 0.4997</td><td>0.6636 / 0.5989</td><td>1.0000 / 1.0000</td></tr><tr><td>F4_STACK</td><td>1.0000 / 1.0000</td><td>0.4967 / 0.4925</td><td>1.0000 / 1.0000</td></tr>

*F0-F3: baseline, per-world selection, inherited. F4: inherited-and-rebound, the unchanged inherited binding,
and a from-scratch search over pair x operator x binding.*

## Hypotheses
- **L1_THIRD_GENERATION_WORKS**: `True`
- **L2_INHERITANCE_LOAD_BEARING**: `True`
- **L3_NO_RE_SEARCH_NEEDED**: `True`
- **L4_LINEAGE_FORK_INFORMATIVE**: `True`
- **L5_NO_REGRESSION**: `True`
- **L6_PERSISTENCE**: `True`
- **L7_GOVERNANCE**: `True`
- **L8_ANTI_HARDCODE**: `True`
- **L9_EXTERNAL_REVIEW**: `BLOCKED`

## What this establishes
1. **The structure transfers; the interface does not.** On the swapped-halves family the inherited binding
   scores **0.4967 / 0.4925** —
   no better than chance — while re-binding the same inherited parts reaches
   **1.0000 / 1.0000**.
2. **Re-searching is unnecessary.** The from-scratch lineage also reaches 1.0000 but costs
   **192 / 192**
   development part-fits against **24 / 24**
   to re-bind the inherited structure. The fork is informative: the extra lineage buys nothing here, and the
   report says so.
3. **Generations 1-2 still hold.** The descendant matches per-world selection on every F0-F2 family, and the
   F3 composite is unchanged at 1.0000.
4. **Persistence and governance** hold: a fresh process reproduces every number exactly; permits fail closed.

## What it still does not show
Three generations, constructed families, one host, and no external reviewer. Third-order RSI remains
**NOT TESTED** — this is inheritance and composition, not a demonstrated improvement of the improvement
process across generations.

