# E237 — Transfer report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

E237 did **not** run a new general transfer experiment. It inherited the E231–E235 transfer line, added one exploratory carry-over arm, and states the limits plainly.

## Inherited results (author-reported by their own bundles, re-verified offline)

| Evolution | Contrast | Result | Limit |
|---|---|---|---|
| E231 | context vs raw/scratch, 3 constructed domains | **59/90 vs 37/90** | method transfer on constructed tasks |
| E232 | content library vs random/scratch | **13/40 vs 1/40** | gains on **shared concepts only** (13 shared, 0 target-only); depth-4 compute arm NOT_SUPPORTED |
| E234 | aligned non-identity transfer | **NOT_SUPPORTED** (4/40) | source coverage confound |
| E235 | coverage-repaired non-identity | **NOT_SUPPORTED** (aligned 20/40 both salts; coverage 6/6 and 5/6) | **target-only 0/20**; hosted stage read-only |
| E236 | retention / guaranteed-coverage / lineage | **in flight** | PART1 frozen only; no result |

## E237 exploratory carry-over

B was learned on top of A's preserved library, and a second B arm was learned from primitives at the same budget.

| Arm | Sealed solved (of 48) |
|---|---|
| A (source) | **25** |
| B with A's library | **10** |
| B from primitives | **13** |

**Result: negative transfer (−3 tasks).** The arm was preregistered as **exploratory and not gating**, and it is reported as measured. It does not contradict E235; it reinforces that a prior library is only useful when the target shares the relevant concepts and the mapping is inferred, not assumed.

## What would count as transfer

1. A frozen source capability.
2. An unfamiliar target family, generated from a salt committed before the run.
3. A mapping/alignment procedure that never sees sealed target data.
4. A depth-matched and compute-matched scratch baseline.
5. A target-only concept subset reported separately (not pooled into a "transfer" total).
6. A fresh-salt replication.

E235 met 1–6 and still failed its 6/6 coverage rule; E237's arm meets 1–6 only in the exploratory sense. **No claim of general transfer is made.**

## Transfer of the learning procedure vs transfer of content

- **Content transfer:** E232/E235 — bounded to shared concepts; 0/20 target-only.
- **Procedure transfer:** E231 — constructed, positive; E232 G7 (learning mechanism) **FAIL**.
- **Research-strategy transfer:** E163 H6/H7 **CONTRADICTED** (cross-interface transfer −0.1196; strategy rankings interface-specific).

## Consequence for the vision

The vision's "apply what it learned to new problems" is **not established**. The evidence supports a narrower statement: CAIN-42 can reuse a learned library on renamed/re-parameterized versions of the same concepts after alignment. It cannot yet create a genuinely new concept from a prior domain, and a mismatched prior can hurt.
