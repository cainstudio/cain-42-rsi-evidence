#!/usr/bin/env python3
"""Standalone verifier for the CLADDER-FULL-1 + LEV-2 external-review packet.

    python3 -I verify_packet_offline.py <packet-dir>

Verifies the packet manifest and Merkle root, both nested bundles, and runs each
bundle's own verifier in a subprocess.  If `attestation.json` is present it also
verifies the reviewer's Ed25519 signature and the roots.  Imports the standard
library and `cryptography` only; no CAIN code.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except Exception:  # pragma: no cover
    Ed25519PublicKey = None

F = []
BUNDLES = ("cladder_full", "lev2")


def ck(ok, why):
    if not ok:
        F.append(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sig_ok(man):
    if Ed25519PublicKey is None or not man.get("public_key") or not man.get("signature"):
        return False
    body = {k: v for k, v in man.items() if k not in ("signature", "signed_at")}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        return True
    except Exception:
        return False


def check_bundle(d: Path):
    man = json.loads((d / "MANIFEST.json").read_text())
    ck(sig_ok(man), f"{d.name}: manifest signature")
    fs = man.get("files") or {}
    for name, h in fs.items():
        p = d / name
        ck(p.is_file(), f"{d.name}: missing {name}")
        if p.is_file():
            ck(sha(p.read_bytes()) == h, f"{d.name}: hash {name}")
    root = (d / "MERKLE_ROOT.txt").read_text().strip()
    ck(root == sha("".join(sorted(fs.values())).encode()), f"{d.name}: merkle root")
    v = sorted(d.glob("verify*offline*.py"))
    ck(bool(v), f"{d.name}: no verifier")
    if v:
        r = subprocess.run([sys.executable, "-I", str(v[0]), str(d)], capture_output=True, text=True)
        ck(r.returncode == 0, f"{d.name}: verifier exit {r.returncode}: {r.stdout.strip()[-200:]}")
    return man, root


def main(d):
    d = Path(d)
    man = json.loads((d / "MANIFEST.json").read_text())
    ck(man.get("schema") == "cain42.review_packet.manifest.v1", "packet schema")
    ck(sig_ok(man), "packet signature")
    fs = man.get("files") or {}
    for name, h in fs.items():
        p = d / name
        ck(p.is_file(), f"packet missing {name}")
        if p.is_file():
            ck(sha(p.read_bytes()) == h, f"packet hash {name}")
    root = (d / "MERKLE_ROOT.txt").read_text().strip()
    ck(root == sha("".join(sorted(fs.values())).encode()), "packet merkle root")
    for name in BUNDLES:
        bd = d / name
        ck(bd.is_dir(), f"bundle dir {name}")
        if bd.is_dir():
            check_bundle(bd)

    att = d / "attestation.json"
    if att.exists():
        a = json.loads(att.read_text())
        body = {k: v for k, v in a.items() if k != "signature"}
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(a["public_key_hex"])).verify(
                bytes.fromhex(a["signature"]), canon(body))
            ok = True
        except Exception:
            ok = False
        ck(ok, "attestation signature")
        ck(a.get("packet_merkle_root") == root, "attestation packet root")
        for b in a.get("bundles", []):
            ck(b.get("verdict") in ("REPRODUCED", "FAILED_TO_REPRODUCE", "PARTIAL"), "attestation verdict")
        if not F:
            print("ATTESTATION OK — reviewer signature and packet roots match")
    else:
        print("ATTESTATION ABSENT — packet verified; external review not obtained")

    if F:
        print("PACKET FAIL")
        for x in F:
            print(" -", x)
        return 1
    print("PACKET OK — both bundles verify from a clean copy; external review is NOT obtained")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
