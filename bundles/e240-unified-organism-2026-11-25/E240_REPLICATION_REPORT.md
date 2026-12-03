# E240 — Replication & Reproduction Report (Gate G18)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Multi-Salt Replication Summary
Every confirmatory track in E240 ran across **3 independent pre-committed cryptographic salts** (`salt_main`, `salt_rep1`, `salt_rep2`) committed in `E240_PREREGISTRATION.json` before any sealed task was generated and revealed post-run in `E240_SALTS_REVEALED.json`.

## Exact Reproduction Commands
1. **Run practice-salt unit & integration suite:**
   ```bash
   python3 -m pytest -q tests/test_e240_organism.py
   ```
2. **Verify the deployed evidence bundle completely offline (zero CAIN imports, zero network):**
   ```bash
   python3 -I verify_e240_offline.py .
   ```
3. **Verify the OMEGA publication seal offline:**
   ```bash
   python3 -I verify_omega_seal.py seals/e240-unified-organism-2026-11-25.json --keys pinned-keys.json
   ```

## Canonical Evidence Location
- `https://clawx.click/evidence/e240-unified-organism-2026-11-25/`
- `https://cainstudio.online/e240.html`
- `https://mcpgate.online/e240.html`
- `https://huggingface.co/spaces/vicentenoriega/CAIN-42`
