#!/usr/bin/env python3
"""Zero-CAIN-import standalone offline verifier for CAIN-42 KSR-22 evidence bundles.

Dependencies: Python standard library + cryptography (Ed25519 verification).
Zero imports from ``cain`` or any CAIN runtime module.

Verifies:
  1. Required bundle files present (MANIFEST.json, MERKLE_ROOT.txt, PUBKEY.hex,
     SIGNATURE.json, KSR22_FREEZE.json, KSR22_HYPOTHESES.json, KSR22_RESULTS.json,
     KSR22_REPORT.json, KSR22_ALGORITHM_REGISTRY.json, KSR22_NEGATIVE_RESULTS.json,
     KSR22_COST_LEDGER.json, KSR22_FINAL_VERIFICATION.json).
  2. SHA-256 of every file matches MANIFEST.json (no extra/missing/modified files).
  3. RFC 6962 binary Merkle root matches MERKLE_ROOT.txt.
  4. Ed25519 signature over MERKLE_ROOT matches PUBKEY.hex & SIGNATURE.json.
  5. Preregistration freeze hash matches KSR22_HYPOTHESES.json byte-for-byte.
  6. Semantic recomputation of headline arm means & H01/H06/H07/H08 raw differences
     directly from raw trial rows inside KSR22_RESULTS.json.
  7. Consistency between KSR22_REPORT.json, KSR22_RESULTS.json, and KSR22_COST_LEDGER.json.
  8. Mandatory public status line & external_reproductions == 0 truthfulness invariant.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

REQUIRED_FILES = [
    "MANIFEST.json",
    "MERKLE_ROOT.txt",
    "PUBKEY.hex",
    "SIGNATURE.json",
    "KSR22_FREEZE.json",
    "KSR22_HYPOTHESES.json",
    "KSR22_RESULTS.json",
    "KSR22_REPORT.json",
    "KSR22_ALGORITHM_REGISTRY.json",
    "KSR22_NEGATIVE_RESULTS.json",
    "KSR22_COST_LEDGER.json",
    "KSR22_FINAL_VERIFICATION.json",
]


def sha256_bytes(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def rfc6962_merkle_root(leaves: list[bytes]) -> str:
    if not leaves:
        return hashlib.sha256(b"").hexdigest()
    level = [sha256_bytes(b"\x00" + lf) for lf in leaves]
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            if i + 1 < len(level):
                nxt.append(sha256_bytes(b"\x01" + level[i] + level[i + 1]))
            else:
                nxt.append(level[i])
        level = nxt
    return level[0].hex()


def verify_bundle(bundle_dir: Path) -> tuple[bool, list[dict]]:
    checks: list[dict] = []

    def rec(name: str, ok: bool, detail: str = ""):
        checks.append({"check": name, "passed": bool(ok), "detail": detail})

    # 1. Required files present
    missing = [f for f in REQUIRED_FILES if not (bundle_dir / f).is_file()]
    rec("required_files_present", len(missing) == 0, f"missing={missing}")
    if missing:
        return False, checks

    # 2. Manifest SHA-256 check (all non-meta files must match exactly)
    man = json.loads((bundle_dir / "MANIFEST.json").read_text(encoding="utf-8"))
    man_files: dict[str, str] = man.get("files", {})
    actual_files = {
        p.relative_to(bundle_dir).as_posix(): sha256_file(p)
        for p in sorted(bundle_dir.rglob("*"))
        if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json")
    }
    rec("manifest_file_hashes_exact", actual_files == man_files and len(man_files) >= 8,
        f"manifest={len(man_files)} actual={len(actual_files)}")

    # 3. RFC 6962 Merkle root
    leaves = [sha256_bytes(f"{k}:{v}".encode("utf-8")) for k, v in sorted(man_files.items())]
    calc_root = rfc6962_merkle_root(leaves)
    stored_root = (bundle_dir / "MERKLE_ROOT.txt").read_text(encoding="utf-8").strip()
    rec("rfc6962_merkle_root_match", calc_root == stored_root, f"root={calc_root[:16]}...")

    # 4. Ed25519 signature verification
    sig_doc = json.loads((bundle_dir / "SIGNATURE.json").read_text(encoding="utf-8"))
    pub_hex = (bundle_dir / "PUBKEY.hex").read_text(encoding="utf-8").strip()
    sig_ok = False
    try:
        if sig_doc.get("merkle_root") == stored_root and sig_doc.get("pubkey_hex") == pub_hex:
            pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub_hex))
            pk.verify(bytes.fromhex(sig_doc["signature_hex"]), stored_root.encode("utf-8"))
            sig_ok = True
    except Exception:
        sig_ok = False
    rec("ed25519_signature_valid", sig_ok, f"pubkey={pub_hex[:16]}...")

    # 5. Preregistration freeze hash binding
    freeze = json.loads((bundle_dir / "KSR22_FREEZE.json").read_text(encoding="utf-8"))
    hyp_sha = sha256_file(bundle_dir / "KSR22_HYPOTHESES.json")
    res = json.loads((bundle_dir / "KSR22_RESULTS.json").read_text(encoding="utf-8"))
    rec("preregistration_freeze_match",
        freeze.get("hypotheses_sha256") == hyp_sha and res.get("preregistration_sha256") == hyp_sha,
        f"hyp_sha={hyp_sha[:16]}...")

    # 6. Semantic recomputation of arm means from raw trial rows
    rows = res.get("rows", [])
    arm_sum = res.get("arm_summary", {})
    arm_ok = len(rows) == res.get("total_worlds") and len(rows) > 0
    if arm_ok:
        for arm in ("KSR22_FULL", "FROZEN_KSR21", "NR_MATCHED", "NR_2X", "HUMAN_BASELINE"):
            vals = [r["arms"][arm]["sealed_primary"] for r in rows]
            mean_v = sum(vals) / len(vals)
            if abs(mean_v - arm_sum[arm]["sealed_primary_mean"]) > 1e-5:
                arm_ok = False
                break
    rec("semantic_arm_means_recomputed", arm_ok, f"n_rows={len(rows)}")

    # 7. Semantic recomputation of H01, H06, H07, H08 mean diffs from raw trial rows
    hyps = {h["id"]: h for h in res.get("hypotheses", [])}
    hyp_ok = True
    checks_map = {
        "H01": [r["arms"]["KSR22_FULL"]["sealed_primary"] - r["arms"]["FROZEN_KSR21"]["sealed_primary"] for r in rows],
        "H06": [r["arms"]["KSR22_FULL"]["sealed_primary"] - r["arms"]["NR_MATCHED"]["sealed_primary"] for r in rows],
        "H07": [r["arms"]["KSR22_FULL"]["sealed_primary"] - r["arms"]["NR_2X"]["sealed_primary"] for r in rows],
        "H08": [r["second_order_snapshots"][-1]["fresh_delta_cap"] - r["second_order_snapshots"][0]["fresh_delta_cap"] for r in rows],
    }
    for hid, diffs in checks_map.items():
        if hid not in hyps or not diffs:
            hyp_ok = False
            break
        m = sum(diffs) / len(diffs)
        if abs(m - hyps[hid]["pooled_mean_diff"]) > 1e-5:
            hyp_ok = False
            break
    rec("semantic_hypotheses_recomputed", hyp_ok, "verified H01/H06/H07/H08 means from raw rows")

    # 8. Report & cost ledger consistency + status line truthfulness
    rep = json.loads((bundle_dir / "KSR22_REPORT.json").read_text(encoding="utf-8"))
    cost = json.loads((bundle_dir / "KSR22_COST_LEDGER.json").read_text(encoding="utf-8"))
    status_ok = (
        rep.get("organization") == "FIRME AI CORPORATION"
        and "AGI: NOT ESTABLISHED" in rep.get("status_line", "")
        and "RSI: EXPERIMENTAL" in rep.get("status_line", "")
        and "LEVEL E: NOT ESTABLISHED" in rep.get("status_line", "")
        and rep.get("external_reproductions_completed") == 0
        and rep.get("paid_api_spend_usd") == cost.get("paid_api_spend_usd")
    )
    rec("report_status_and_cost_consistent", status_ok, f"api_usd={cost.get('paid_api_spend_usd')}")

    # 9. Algorithm registry structural novelty audit
    reg = json.loads((bundle_dir / "KSR22_ALGORITHM_REGISTRY.json").read_text(encoding="utf-8"))
    reg_ok = (
        reg.get("cosmetic_admissions") == 0
        and reg.get("admitted_count", 0) > 0
        and reg.get("rejected_count", 0) > 0
    )
    rec("algorithm_registry_integrity", reg_ok, f"admitted={reg.get('admitted_count')} rejected={reg.get('rejected_count')}")

    # 10. Negative results file non-empty & honest
    neg = json.loads((bundle_dir / "KSR22_NEGATIVE_RESULTS.json").read_text(encoding="utf-8"))
    rec("negative_results_preserved", neg.get("count", 0) >= 1 and len(neg.get("items", [])) == neg.get("count", 0),
        f"negative_items={neg.get('count')}")

    # 11. Final verification gate schema (A..Z = 26 gates)
    fv = json.loads((bundle_dir / "KSR22_FINAL_VERIFICATION.json").read_text(encoding="utf-8"))
    gates = fv.get("acceptance_gates", {})
    valid_vals = {"PASS", "PARTIAL", "FAIL", "BLOCKED"}
    gates_ok = (len(gates) == 26 and all(g.get("status") in valid_vals for g in gates.values()))
    rec("acceptance_gates_A_to_Z_valid", gates_ok, f"gates={len(gates)}")

    # 12. Strict budget ceiling check across all raw rows
    budget_ok = all(
        r["arms"]["KSR22_FULL"]["evals"] <= 1120 and r["arms"]["NR_MATCHED"]["evals"] <= 1120 and r["arms"]["NR_2X"]["evals"] <= 2240
        for r in rows
    )
    rec("strict_budget_ceiling_all_rows", budget_ok, f"checked {len(rows)} rows")

    return all(c["passed"] for c in checks), checks


def main() -> int:
    bdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    ok, checks = verify_bundle(bdir)
    print(json.dumps({
        "bundle": str(bdir),
        "passed": sum(1 for c in checks if c["passed"]),
        "total": len(checks),
        "all_passed": ok,
        "checks": checks,
    }, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
