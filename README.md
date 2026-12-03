# CAIN-42 — RSI Evidence

**CAIN-42 is an AGI–RSI superorganism on a Byzantine trust fabric. It doesn't read prompts; it gates actions.** Main repo: [CAIN-42-Superorganism](https://github.com/cainstudio/CAIN-42-Superorganism)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

This repo holds **every OMEGA-sealed recursive-self-improvement, organism and research bundle** CAIN-42 has published: **439 bundles**, each preregistered, sealed and checkable offline. Positive, partial and negative results are all here. The organism publishes its failures the same way it publishes its wins.

What's in here: governed-memory RSI across missions (KSR line), sparse-discovery methods (SIA line), decision-grade stopping (DG7, CTD, CSP), inheritance and meta-research organisms (PRS, META, IOP, ORG, SYNTH, OEL), superorganism quorum laws (E356–E370), and the decidability audit of the line itself (RSD-1).

**Full list:** [INDEX.md](INDEX.md) · machine-readable [INDEX.json](INDEX.json)


## Audit it in under 60 seconds

```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-rsi-evidence && cd cain-42-rsi-evidence
pip install cryptography
python3 verify_all.py            # 60 s: hash every file, check every Merkle root against its OMEGA seal,
                                 # re-run every fast verifier, then a random sample of slow ones
CAIN_AUDIT_SEED=my-seed python3 verify_all.py   # you choose the random sample
python3 verify_all.py --full     # re-run every bundle verifier (slow ones take minutes; see VERIFY_TIMING.json)
python3 verify_all.py ksr28      # one bundle, full
```

`verify_all.py` is ~200 lines of standard-library Python that you can read before running. It never modifies the repo: every verifier runs in a temporary copy. Our own run is in `REFERENCE_RESULTS.json`, so you can compare yours with ours. Failures are printed with their published explanation, not hidden. The last line reads `UNEXPLAINED FAILURES: 0`, or names each unexpected failure.
