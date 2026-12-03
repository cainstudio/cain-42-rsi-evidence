# CAIN-42 E270 — Turnkey Independent External Reviewer Clean-Room Attestation Kit (Gate G24)

**Legal Entity:** FIRME AI CORPORATION · **CAIN-42 is an AGI–RSI research organism.** · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Gate G24 Status:** **`PARTIAL`** (Independent third-party human reviewer sign-off not yet obtained).

## One-Command Clean-Room Verification Protocol

Run the following bash commands on any clean Linux/macOS machine with Python 3.10+ and `cryptography` (zero CAIN-42 code installed):

```bash
set -euo pipefail
BUNDLE_URL="https://clawx.click/evidence/e270-quotient-organism-2026-11-25"
WORKDIR="$(mktemp -d /tmp/cain42_e270_clean_audit.XXXXXX)"
trap 'rm -rf "$WORKDIR"' EXIT

curl -fsSL "$BUNDLE_URL/E270_MANIFEST.json" -o "$WORKDIR/E270_MANIFEST.json"
curl -fsSL "$BUNDLE_URL/E270_SIGNED_BODY.json" -o "$WORKDIR/E270_SIGNED_BODY.json"
curl -fsSL "$BUNDLE_URL/E270_MERKLE_ROOT.txt" -o "$WORKDIR/E270_MERKLE_ROOT.txt"
curl -fsSL "$BUNDLE_URL/verify_e270_offline.py" -o "$WORKDIR/verify_e270_offline.py"

python3 - "$WORKDIR" "$BUNDLE_URL" <<'PY'
import json, sys, urllib.request
from pathlib import Path
w, base = Path(sys.argv[1]), sys.argv[2].rstrip("/") + "/"
m = json.loads((w / "E270_MANIFEST.json").read_text("utf-8"))
for fn in m["files"]:
    if not (w / fn).exists():
        urllib.request.urlretrieve(base + fn, w / fn)
print(f"Downloaded {len(m['files'])} files.")
PY

python3 "$WORKDIR/verify_e270_offline.py" "$WORKDIR"
curl -fsSL "https://clawx.click/evidence/omega-publication-seals/seals/e270-quotient-organism-2026-11-25.json" | python3 -m json.tool
```

## Independent Verification Checklist (26 Checks)
1. Confirms SHA-256 of every file in `E270_MANIFEST.json`, RFC 6962 binary Merkle root, and Ed25519 signature.
2. Independently re-executes all **41** symbolic witnesses across **6 unseen domains** (`bool_circuit`, `grid_ca`, `noninvertible_pipeline`, `openworld_fsm`, `perm_cipher`, `stack_vm`).
3. Independently recalculates primary RSI (`AST8` vs frozen `E262`), `CLadder v1` (`1,440` questions), `real_code_repair`, Causal BMA, and 12-role Collective statistics from raw arrays and enforces zero numerical `p = 0`.
4. Confirms `G23 = PARTIAL` (`CLadder v1` + `ARC-AGI-2` executed; `SWE-bench Pro`/`OSWorld-Verified`/`METR` honestly `BLOCKED`) and `G24 = PARTIAL` (awaiting external human sign-off).
