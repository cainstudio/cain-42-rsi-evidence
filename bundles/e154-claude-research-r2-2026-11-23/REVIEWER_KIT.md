# E154 Phase 1 reviewer kit

1. `python3 -I verify_e154_offline.py .` (stdlib only).
2. Open `literature/LITERATURE_INDEX.json`; every URL is a real source returned by the API's web search and fetched independently (`literature/SOURCE_VERIFICATION.json`).
3. `E154_API_REQUEST_LEDGER.jsonl` has every paid request (role, model, request id, tokens, estimated cost, response SHA-256; no prompts, no keys).
4. `E154_EVIDENCE_AUDIT.json` lists numbers the Director cited that are not in the evidence.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
