#!/usr/bin/env python3
"""One-hour, clean-copy verification of the Level-E chain. Stdlib only.

Usage: python3 verify_all.py <packet_dir>
For each included bundle: copy it to a fresh temp dir, run its own standalone verifier with
`python3 -I`, require exit 0, then check the seal index says ALLOWED and the Merkle root matches
the bundle's MERKLE_ROOT.txt. This is record-level: it does not re-execute the engine.
"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

BUNDLES = ("levx-powered-level-e-2026-12-01", "ler1-level-e-replication-2026-12-01",
           "ler2-cost-of-discovery-2026-12-01")


def sha(p):
    import hashlib
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent)
    idx = json.loads((root / "SEAL_INDEX.json").read_text())["seals"]
    rows = []
    ok_all = True
    for name in BUNDLES:
        src = root / name
        verifier = next((p for p in src.glob("verify*offline*.py")), None) if src.exists() else None
        if verifier is None:
            rows.append({"bundle": name, "ok": False, "reason": "bundle or verifier missing"}); ok_all = False; continue
        tmp = Path(tempfile.mkdtemp(prefix="le_review_"))
        dst = tmp / name
        shutil.copytree(src, dst)
        p = subprocess.run([sys.executable, "-I", str(dst / verifier.name), str(dst)],
                           capture_output=True, text=True)
        merkle = (dst / "MERKLE_ROOT.txt").read_text().strip()
        man = json.loads((dst / "MANIFEST.json").read_text())
        row = idx.get(name) or {}
        signer_ok = bool(row) and row.get("verdict") == "ALLOWED" and row.get("merkle_root") == merkle
        engine_ok = man.get("merkle_root") == merkle
        row_ok = p.returncode == 0 and signer_ok and engine_ok
        rows.append({"bundle": name, "verifier_exit": p.returncode,
                     "verifier_out": (p.stdout or p.stderr).strip()[-200:],
                     "merkle_root": merkle, "seal": row.get("seal_label"),
                     "seal_allowed": signer_ok, "manifest_bound": engine_ok, "ok": row_ok})
        ok_all = ok_all and row_ok
        shutil.rmtree(tmp)
    out = {"schema": "cain42.level_e.review.v1", "packet": str(root),
           "bundles": rows, "all_ok": ok_all,
           "note": "record-level clean-copy verification; not an independent re-execution; no engine source is shipped"}
    (root / "RESULT.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
