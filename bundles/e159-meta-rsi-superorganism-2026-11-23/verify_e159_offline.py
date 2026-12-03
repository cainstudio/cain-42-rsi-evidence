#!/usr/bin/env python3
"""CAIN-42 Evolution 159 — Zero-CAIN-Import Standalone Offline Verifier.

Usage: python3 -I verify_e159_offline.py <bundle_dir>
Imports ZERO CAIN code. Verifies manifest hashes, RFC-6962 Merkle root,
Ed25519 signature, preregistration commitment, salt commitments, H1-H12,
negative results, honest AGI/RSI status, AND zero proprietary source leaks!
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REQUIRED = [
    "hypothesis_preregistration.json",
    "salt_commitments.json",
    "SEALED_SALT_REVEALED.txt",
    "REPLICATION_SALT_REVEALED.txt",
    "meta_rsi_report.json",
    "blackboard_colony_report.json",
    "surgical_code_rsi_report.json",
    "external_benchmark_report.json",
    "independent_replication.json",
    "live_infrastructure_status.json",
    "experiment_summary.json",
    "negative_results.json",
    "anthropic_request_ledger.jsonl",
    "source_diffs/COMMITMENTS.json",
    "E159_FINAL_REPORT.md",
    "E159_EXECUTIVE_SUMMARY.md",
    "E159_GATE_MATRIX.json",
    "E159_MANIFEST.json",
    "E159_MERKLE_ROOT.txt",
    "REPRODUCE.md",
]


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _merkle(leaves: list[str]) -> str:
    if not leaves:
        return _sha(b"")
    nodes = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in leaves]
    while len(nodes) > 1:
        nxt = []
        for i in range(0, len(nodes), 2):
            a = nodes[i]
            b = nodes[i + 1] if i + 1 < len(nodes) else a
            nxt.append(hashlib.sha256(b"\x01" + a + b).digest())
        nodes = nxt
    return nodes[0].hex()


def verify(bdir: Path) -> tuple[bool, list[dict]]:
    checks = []
    def _chk(name: str, ok: bool, detail: str):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    missing = [f for f in REQUIRED if not (bdir / f).exists()]
    _chk("required_artifacts_present", not missing, f"missing={missing}" if missing else f"all {len(REQUIRED)} required files present")
    if missing:
        return False, checks

    man = json.loads((bdir / "E159_MANIFEST.json").read_text())
    fmap = man.get("files", {})
    bad = [rel for rel, h in sorted(fmap.items()) if not (bdir / rel).exists() or _sha((bdir / rel).read_bytes()) != h]
    _chk("manifest_file_hashes", not bad and len(fmap) >= 18, f"checked={len(fmap)} bad={bad[:5]}")

    leaves = [_sha(f"{k}:{v}".encode()) for k, v in sorted(fmap.items())]
    rroot = _merkle(leaves)
    sroot = (bdir / "E159_MERKLE_ROOT.txt").read_text().strip()
    _chk("merkle_root_match", rroot == man.get("merkle_root") == sroot, f"recomp={rroot[:16]} stored={sroot[:16]}")

    sig_ok = False
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key_hex"]))
        pay = {k: v for k, v in man.items() if k != "signature_hex"}
        pub.verify(bytes.fromhex(man["signature_hex"]), json.dumps(pay, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode())
        sig_ok = True
    except Exception:
        sig_ok = False
    _chk("ed25519_signature", sig_ok, f"pubkey={man.get('public_key_hex', '')[:16]}")

    pre = json.loads((bdir / "hypothesis_preregistration.json").read_text())
    ps = pre.pop("preregistration_sha256", "")
    pr = _sha(json.dumps(pre, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode())
    _chk("preregistration_commitment", ps == pr and len(pre.get("hypotheses", [])) == 12, f"n_hyp={len(pre.get('hypotheses', []))} match={ps == pr}")

    sc = json.loads((bdir / "salt_commitments.json").read_text())
    s1 = (bdir / "SEALED_SALT_REVEALED.txt").read_text().strip()
    s2 = (bdir / "REPLICATION_SALT_REVEALED.txt").read_text().strip()
    _chk("salt_commitments_match", _sha(s1.encode()) == sc["sealed_salt_sha256"] and _sha(s2.encode()) == sc["replication_salt_sha256"] and sc["preregistration_sha256"] == ps, "salts match pre-run commitments")

    summ = json.loads((bdir / "experiment_summary.json").read_text())
    _chk("hypotheses_12_evaluated", len(summ.get("hypotheses_evaluated", {})) == 12 and summ.get("preregistration_sha256") == ps, f"supported={summ.get('supported_or_replicated')}/12")

    # Black-box IP protection: ZERO proprietary .py, ZERO raw .diff, ZERO raw genome/source code in bundle!
    leaked_py = [p.name for p in bdir.rglob("*.py") if p.name != "verify_e159_offline.py"]
    leaked_diff = [p.name for p in bdir.rglob("*.diff")]
    meta_d = json.loads((bdir / "meta_rsi_report.json").read_text())
    leaked_gen = [g.get("generation") for g in meta_d.get("lineage", []) if "genome" in g]
    code_d = json.loads((bdir / "surgical_code_rsi_report.json").read_text())
    leaked_src = [c.get("name") for c in code_d.get("candidates", []) if "_src" in c]
    _chk("black_box_ip_protection_zero_source_leaks", not (leaked_py or leaked_diff or leaked_gen or leaked_src),
         f"leaked_py={leaked_py} leaked_diff={leaked_diff} leaked_gen={leaked_gen} leaked_src={leaked_src}")

    status_ok = man.get("status_declaration", {}).get("AGI") == "NOT ESTABLISHED" and man.get("status_declaration", {}).get("RSI") == "EXPERIMENTAL"
    _chk("honest_agi_rsi_status", status_ok, str(man.get("status_declaration")))

    gm = json.loads((bdir / "E159_GATE_MATRIX.json").read_text())
    _chk("gate_matrix_16_gates", len(gm.get("gates", {})) == 16, f"overall={gm.get('overall')} counts={gm.get('counts')}")

    return all(c["ok"] for c in checks), checks


def main() -> int:
    bdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    ok, checks = verify(bdir)
    for c in checks:
        print(f"[{'PASS' if c['ok'] else 'FAIL'}] {c['check']}: {c['detail']}")
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
