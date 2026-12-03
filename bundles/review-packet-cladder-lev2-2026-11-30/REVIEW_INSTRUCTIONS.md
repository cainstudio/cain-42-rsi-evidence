# External review — CLADDER-FULL-1 and LEV-2

Status: **AWAITING_EXTERNAL_REVIEWER**. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

You need Python 3.10+ and `cryptography`. No CAIN code is imported.

1. Verify the packet and both bundles from a clean copy:

       python3 -I verify_packet_offline.py .

   Expected: `PACKET OK`, both bundle verifiers exit 0.

2. Read the two records:

   - `cladder_full/REPORT.md` — the full official CLADDER v1 release, story-disjoint.
     The headline is +0.2893 (combo_a) and +0.2986 (unseen_b) at MDE 0.031,
     replicated at +0.2699/+0.2693; story-clustered 8/9, 9/9, 12/12, 12/12.
     One story regressed (`simpson_hospital` −0.028).
   - `lev2/REPORT.md` — a frontier model rewrote its own proposer. First order passed
     (H5 +0.0363, p=0.00217); the self-rewrite failed (H2 −0.0161, H4 −0.0203 vs random).
     Verdict `IMPROVER_NOT_IMPROVED`.

3. Try to falsify, not just re-run. Useful attacks:

   - replace `cladder_full/CELLS.json` with a copy where one story's counts differ;
   - change a verdict in `lev2/LEV2_RESULT.json`;
   - alter a manifest file hash or the Merkle root;
   - run either nested verifier directly:
     `python3 -I cladder_full/verify_cladder_full_offline.py cladder_full`.

   Each should fail. If any passes, that is a finding — report it.

4. If you accept the record, sign an attestation:

   - copy `ATTESTATION_TEMPLATE.json` to `attestation.json`;
   - fill `reviewer`, `date`, `bundles[*].verdict` (`REPRODUCED` / `FAILED_TO_REPRODUCE`
     / `PARTIAL`), `notes`, and your `public_key_hex`;
   - sign the canonical JSON **without** the `signature` field using Ed25519;
   - put the hex signature in `signature`;
   - send `attestation.json` and your public key out of band.

   `verify_packet_offline.py .` will verify the attestation and print `ATTESTATION OK`.
   A failed reproduction is published unedited, exactly like a pass.

Limits you should carry into any attestation: constructed surface change on real
CLADDER content; 9 and 12 held-out stories; one deterministic solver; one host; the
LEV-2 process space is declared (5,400 configs); no model weights were trained.
