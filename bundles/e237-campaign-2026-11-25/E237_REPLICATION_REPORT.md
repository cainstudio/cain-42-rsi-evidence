# E237 — Replication report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## 1. E237 clean-copy verification

The sealed core bundle was copied to a clean directory and verified by its own standalone verifier:

```bash
cp -a clawx-site/evidence/e237-persistent-organism-2026-11-25 /tmp/e237-clean
python3 -I /tmp/e237-clean/verify_e237_offline.py /tmp/e237-clean
```

Result: **37/37 checks**, `PERSISTENT_GOVERNED_ORGANISM_SUPPORTED`, 48 witnesses re-applied.

## 2. Semantic tamper suite

Nine fixtures, each edited and **re-signed** with the same self-generated key, then rejected:

| Fixture | Rejected |
|---|---|
| witness output changed | yes |
| journal hash changed | yes |
| verdict flipped | yes |
| kill-switch effect count changed | yes |
| conformance result flipped | yes |
| recovery record removed | yes |
| salt commitment changed | yes |
| unlisted file added | yes |
| engine source added | yes |
| **control, untouched** | **passes** |

## 3. Published replication kit

`python3 scripts/replication/run_all.py` re-verifies every published bundle from a clean copy, checks its OMEGA seal and its Merkle root.

- Before E237: **15/15 PASS** (E180, E183, E184, E185, E186, E188-V, E201, E202, E203, E205, E231, E232, E233, E234, E235).
- After E237 is published: **16/16** (E237 added).
- Scope: **record-level**; the kit runs each bundle's own verifier and does not re-execute the engines.

## 4. Regression tests

```bash
python3 -m pytest tests/test_e237.py -q
# 7 passed
```

## 5. Known non-reproducible items

- The exact wall-clock numbers vary by host load; the journal hashes do not.
- The hostile concurrency outcomes are deterministic in outcome (0 duplicates, 0 post-fence effects) but the interleaving is not.
- The engine source is withheld, so a third party cannot re-run the learner; they can re-apply every published witness and re-check every signature and chain.

## 6. Reproduction commands

```bash
python3 -m cain.cain2027.e237.run
python3 -m cain.cain2027.e237.lab artifacts/e237/bundle
python3 scripts/evolution237/report.py
python3 scripts/evolution237/build_e237.py
python3 scripts/evolution237/tamper_e237.py
python3 scripts/evolution237/registry_campaign.py
python3 -I artifacts/e237/bundle/verify_e237_offline.py artifacts/e237/bundle
python3 scripts/replication/run_all.py
```
