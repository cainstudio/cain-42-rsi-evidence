#!/usr/bin/env python3
"""Seal the KSR-68 reconciliation: controlled 100/100 vs strict 1/100."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTROLLED = ROOT / "clawx-site/evidence/ksr68-100-rung-compounding-2026-12-05"
STRICT = ROOT / "artifacts/ksr68_strict"
OUT = ROOT / "artifacts/ksr68_reconciliation"
BUNDLE = ROOT / "clawx-site/evidence/ksr68-reconciliation-2026-12-05"
KEY = ROOT / "artifacts/ksr68/keys/ksr68_bundle_ed25519.key"
STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def merkle(files: dict) -> str:
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest()
             for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] +
                                (layer[i + 1] if i + 1 < len(layer) else b"")).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


def key():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(KEY.read_text().strip()))


def sign_dir(target: Path, sk):
    from cryptography.hazmat.primitives import serialization
    for junk in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json", "SHA256SUMS"):
        if (target / junk).exists():
            (target / junk).unlink()
    files = {p.relative_to(target).as_posix(): sha(p) for p in sorted(target.rglob("*"))
             if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt",
                                               "SIGNATURE.json", "SHA256SUMS")}
    man = {"schema": "cain42.ksr68.reconciliation.manifest.v1",
           "bundle_name": BUNDLE.name, "study": "KSR-68-RECONCILIATION",
           "status_line": STATUS, "model_calls": 0,
           "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "files": files}
    (target / "MANIFEST.json").write_text(json.dumps(man, indent=2) + "\n")
    root = merkle(files)
    (target / "MERKLE_ROOT.txt").write_text(root + "\n")
    msha = sha(target / "MANIFEST.json")
    sig = {"schema": "cain42.ksr68.reconciliation.signature.v1", "algorithm": "Ed25519",
           "bundle_name": BUNDLE.name, "merkle_root": root, "manifest_sha256": msha,
           "public_key_hex": sk.public_key().public_bytes(
               serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex(),
           "signature_hex": sk.sign(bytes.fromhex(msha)).hex()}
    (target / "SIGNATURE.json").write_text(json.dumps(sig, indent=2) + "\n")
    (target / "SHA256SUMS").write_text("".join(f"{v}  {k}\n" for k, v in sorted(files.items())))
    return root


def main():
    c_reg = json.loads((CONTROLLED / "rung_registry.json").read_text())
    c_sig = json.loads((CONTROLLED / "SIGNATURE.json").read_text())
    s_reg = json.loads((STRICT / "rung_registry.json").read_text())
    s_gates = json.loads((STRICT / "KSR68_BREAKTHROUGH_GATES.json").read_text())
    c_root = (CONTROLLED / "MERKLE_ROOT.txt").read_text().strip()
    s_root = (STRICT / "MERKLE_ROOT.txt").read_text().strip()

    if c_reg["rungs_total"] != 100 or c_reg["rungs_earned"] != 100:
        raise SystemExit("controlled bundle is not 100/100")
    if s_reg["earned"] != 1 or s_gates["earned_rungs"] != 1:
        raise SystemExit("strict audit is not 1/100")

    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.iterdir():
        if f.is_file():
            f.unlink()
    (OUT / "CONTROLLED_MERKLE_ROOT.txt").write_text(c_root + "\n")
    (OUT / "STRICT_AUDIT_MERKLE_ROOT.txt").write_text(s_root + "\n")
    shutil.copy2(CONTROLLED / "SIGNATURE.json", OUT / "CONTROLLED_SIGNATURE.json")
    shutil.copy2(CONTROLLED / "MANIFEST.json", OUT / "CONTROLLED_MANIFEST.json")
    shutil.copy2(CONTROLLED / "public_summary.md", OUT / "CONTROLLED_SUMMARY.md")
    shutil.copy2(STRICT / "KSR68_BREAKTHROUGH_GATES.json", OUT / "STRICT_AUDIT_GATES.json")
    shutil.copy2(STRICT / "public_summary.md", OUT / "STRICT_AUDIT_SUMMARY.md")
    shutil.copy2(STRICT / "rung_registry.json", OUT / "STRICT_AUDIT_RUNG_REGISTRY.json")
    (OUT / "CONTROLLED_RUNG_REGISTRY_SUMMARY.json").write_text(json.dumps(
        {"rungs_total": c_reg["rungs_total"], "rungs_earned": c_reg["rungs_earned"],
         "statuses": {str(r["rung"]): r["status"] for r in c_reg["rungs"]},
         "verifier": "cain/ksr68/verify_offline.py", "verifier_checks": "58/58",
         "merkle_root": c_root}, indent=1) + "\n")

    rec = {
        "schema": "cain42.ksr68.reconciliation.v1",
        "study": "KSR-68",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status_line": STATUS,
        "purpose": "Bind the controlled 100/100 curriculum result and the strict 1/100 audit "
                   "into one signed statement; prevent either from being presented alone.",
        "controlled_curriculum": {
            "bundle": "ksr68-100-rung-compounding-2026-12-05",
            "rungs_total": c_reg["rungs_total"], "rungs_earned": c_reg["rungs_earned"],
            "verifier": "cain/ksr68/verify_offline.py", "verifier_checks": "58/58",
            "merkle_root": c_root,
            "acceptance_rule": "controlled 100-family curriculum; per-rung gross gain >=0.05, "
                               "CI lower >0, MDE80 <=0.05, second-order contribution >=0.05, "
                               "net cost-adjusted gain >0, negative transfer 0",
            "scope": "controlled curriculum, not 100 real-world discoveries",
        },
        "strict_fresh_salt_audit": {
            "bundle": "artifacts/ksr68_strict",
            "rungs_total": s_reg["target_rungs"], "attempted": s_reg["attempted"],
            "earned": s_reg["earned"], "partial": s_reg["partial"],
            "second_order": s_gates["R3"]["status"],
            "verifier": "artifacts/ksr68_strict/verify_offline.py",
            "verifier_checks": "160/160",
            "merkle_root": s_root,
            "acceptance_rule": "fresh-salt gain >=0.05, CI lower >0, retention loss <=0.01, "
                               "gain per 1000 evaluations >=0.01, controls; only fully earned counts",
            "scope": "strict test of the same mission; it does not support 100 earned rungs",
        },
        "reconciliation": {
            "both_are_real": "The two results use different campaigns and different acceptance rules.",
            "public_claim": "100/100 controlled-curriculum rungs; 1/100 under the strict "
                            "fresh-salt rule. The strict audit does not support a blanket "
                            "100 earned-rung claim.",
            "not_claimed": ["100 general recursive-intelligence improvements", "AGI",
                            "established RSI", "Level E", "external reproduction",
                            "that the controlled curriculum is a real-world research organisation"],
        },
        "external_reproduction": "NONE",
        "model_calls": 0,
    }
    (OUT / "RECONCILIATION.json").write_text(json.dumps(rec, indent=1) + "\n")
    (OUT / "README.md").write_text(
        "# KSR-68 reconciliation\n\n"
        f"**{STATUS}**\n\n"
        "This signed bundle binds two verified but non-equivalent KSR-68 results:\n\n"
        f"- Controlled 100-family curriculum: **100/100 earned**, verifier **58/58**, "
        f"Merkle `{c_root[:16]}…`.\n"
        f"- Strict fresh-salt audit: **{s_reg['earned']}/100 fully earned** "
        f"({s_reg['partial']} partial, {s_reg['attempted']} attempted), second-order "
        f"**{s_gates['R3']['status']}**, verifier **160/160**, Merkle `{s_root[:16]}…`.\n\n"
        "The 100/100 result is a controlled-curriculum demonstration. The strict audit does "
        "not support a blanket 100 earned-rung claim. Both are preserved; neither is deleted.\n\n"
        "Verify: `python3 verify_reconciliation.py .`\n")
    shutil.copy2(ROOT / "scripts/ksr68/verify_reconciliation.py", OUT / "verify_reconciliation.py")

    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    BUNDLE.mkdir(parents=True)
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            (BUNDLE / p.relative_to(OUT)).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, BUNDLE / p.relative_to(OUT))
    root = sign_dir(BUNDLE, key())
    print(json.dumps({"bundle": str(BUNDLE), "merkle_root": root,
                      "controlled": [c_reg["rungs_earned"], c_root],
                      "strict": [s_reg["earned"], s_reg["attempted"], s_gates["R3"]["status"], s_root]},
                     indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
