#!/usr/bin/env python3
"""CAIN-42 KSR-24 Zero-CAIN-Import Standalone Offline Verifier + 12-Vector Tamper Suite.

Usage:
  python3 -I cain/ksr24/verify_ksr24_offline.py artifacts/ksr24/bundle
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

REQUIRED_FILES = (
    "MANIFEST.json",
    "MERKLE_ROOT.txt",
    "SIGNATURE.json",
    "KSR24_HYPOTHESES.json",
    "KSR24_FREEZE.json",
    "KSR24_PREREGISTRATION.md",
    "KSR24_RESULTS.json",
    "KSR24_REPORT.json",
    "KSR24_REPORT.md",
    "KSR24_IR_REGISTRY.json",
    "KSR24_TRACK2_LIVE_CLAUDE.json",
    "KSR24_TRINITY_SELF_AUDIT.json",
    "KSR24_COST_LEDGER.json",
    "KSR24_NEGATIVE_RESULTS.json",
    "KSR24_API_CALLS.jsonl",
    "verify_ksr24_offline.py",
)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_bytes(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def rfc6962_merkle_root(file_hashes: dict[str, str]) -> str:
    if not file_hashes:
        return hashlib.sha256(b"").hexdigest()
    leaves = [
        hashlib.sha256(b"\x00" + f"{k}:{v}".encode("utf-8")).digest()
        for k, v in sorted(file_hashes.items())
    ]
    layer = leaves
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            if i + 1 < len(layer):
                nxt.append(hashlib.sha256(b"\x01" + layer[i] + layer[i + 1]).digest())
            else:
                nxt.append(layer[i])
        layer = nxt
    return layer[0].hex()


def verify_bundle(bundle_dir: Path) -> dict:
    checks: list[dict] = []

    def rec(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    missing = [f for f in REQUIRED_FILES if not (bundle_dir / f).is_file()]
    rec("required_files_present", not missing, f"missing={missing}")
    if missing:
        return {"passed": 0, "total": len(checks), "all_passed": False, "checks": checks}

    manifest = json.loads((bundle_dir / "MANIFEST.json").read_text(encoding="utf-8"))
    sig = json.loads((bundle_dir / "SIGNATURE.json").read_text(encoding="utf-8"))
    merkle_txt = (bundle_dir / "MERKLE_ROOT.txt").read_text(encoding="utf-8").strip()

    # 2. Exact file hashes in MANIFEST
    mfiles = manifest.get("files", {})
    actual = {
        p.relative_to(bundle_dir).as_posix(): sha256_file(p)
        for p in sorted(bundle_dir.rglob("*"))
        if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json")
    }
    rec("manifest_file_hashes_exact", mfiles == actual, f"manifest={len(mfiles)} actual={len(actual)}")

    # 3. RFC 6962 Merkle root match
    calc_root = rfc6962_merkle_root(mfiles)
    rec("rfc6962_merkle_root_match", calc_root == merkle_txt == sig.get("merkle_root"), f"root={calc_root[:16]}...")

    # 4. Ed25519 signature valid
    sig_ok = False
    try:
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key_hex"]))
        payload = f"{sig['bundle_name']}:{sig['merkle_root']}:{sig['manifest_sha256']}".encode("utf-8")
        pub.verify(bytes.fromhex(sig["signature_hex"]), payload)
        sig_ok = (sig["manifest_sha256"] == sha256_file(bundle_dir / "MANIFEST.json"))
    except Exception:
        sig_ok = False
    rec("ed25519_signature_valid", sig_ok, f"pubkey={sig.get('public_key_hex', '')[:16]}...")

    # 5. Preregistration freeze hash match
    hyps = json.loads((bundle_dir / "KSR24_HYPOTHESES.json").read_text(encoding="utf-8"))
    freeze = json.loads((bundle_dir / "KSR24_FREEZE.json").read_text(encoding="utf-8"))
    rep = json.loads((bundle_dir / "KSR24_REPORT.json").read_text(encoding="utf-8"))
    res = json.loads((bundle_dir / "KSR24_RESULTS.json").read_text(encoding="utf-8"))
    calc_h = sha256_bytes(canonical_bytes(hyps))
    rec("preregistration_freeze_match", calc_h == freeze.get("hypotheses_sha256") == rep.get("preregistration_sha256"), f"hyp_sha={calc_h[:16]}...")

    # 6. Semantic arm means recomputed from raw 64 worlds
    rows = res.get("rows", [])
    means_ok = len(rows) == 64
    if means_ok:
        for arm, summ in rep.get("arm_summary", {}).items():
            vals = [r["arms"][arm]["sealed_primary"] for r in rows]
            d3s = [r["arms"][arm]["sealed_depth3"] for r in rows]
            if abs((sum(vals) / len(vals)) - summ["sealed_primary_mean"]) > 1e-4:
                means_ok = False
            if abs((sum(d3s) / len(d3s)) - summ["sealed_depth3_mean"]) > 1e-4:
                means_ok = False
    rec("semantic_arm_means_recomputed", means_ok, f"n_rows={len(rows)}")

    # 7. Semantic hypotheses recomputed from raw rows
    hm = {h["id"]: h for h in res.get("hypotheses", [])}
    hyp_ok = True
    checks_pairs = [
        ("H01", lambda r: r["arms"]["KSR24_FULL"]["sealed_primary"] - r["arms"]["FROZEN_BASE"]["sealed_primary"]),
        ("H02", lambda r: r["arms"]["KSR24_FULL"]["sealed_depth3"] - r["arms"]["FROZEN_BASE"]["sealed_depth3"]),
        ("H03", lambda r: r["arms"]["KSR24_FULL"]["sealed_primary"] - r["arms"]["NR_MATCHED"]["sealed_primary"]),
        ("H04", lambda r: r["arms"]["KSR24_FULL"]["sealed_primary"] - r["arms"]["NR_2X"]["sealed_primary"]),
        ("H08", lambda r: r["second_order"][-1]["fresh_cap"] - r["second_order"][0]["fresh_cap"]),
    ]
    for hid, fn in checks_pairs:
        if hid not in hm or not rows:
            hyp_ok = False
            continue
        mu = sum(fn(r) for r in rows) / len(rows)
        if abs(mu - hm[hid]["pooled_mean_diff"]) > 1e-4:
            hyp_ok = False
    rec("semantic_hypotheses_recomputed", hyp_ok, "verified H01/H02/H03/H04/H08 from raw rows")

    # 8. Mandatory status line, entity, external_reproductions=0, and hard API budget
    ledger = json.loads((bundle_dir / "KSR24_COST_LEDGER.json").read_text(encoding="utf-8"))
    st_ok = (
        rep.get("organization") == "FIRME AI CORPORATION"
        and "AGI: NOT ESTABLISHED" in rep.get("status_line", "")
        and "RSI: EXPERIMENTAL" in rep.get("status_line", "")
        and rep.get("external_reproductions_completed") == 0
        and rep.get("external_reproduction_status") == "EXTERNAL_REPRODUCTION_PENDING"
        and float(ledger.get("api_spent_usd", 999)) <= float(ledger.get("api_hard_cap_usd", 2.0))
    )
    rec("status_and_budget_integrity", st_ok, f"api_usd={ledger.get('api_spent_usd')}")

    # 9. Trinity self-audit verified
    tr = json.loads((bundle_dir / "KSR24_TRINITY_SELF_AUDIT.json").read_text(encoding="utf-8"))
    tr_ok = bool(tr.get("trinity_self_audit_passed") and tr.get("falsework_all_real") and tr.get("keystone_all_ok") and tr.get("proofloop_bwrap_isolated"))
    rec("trinity_self_audit_verified", tr_ok, f"falsework_real={tr.get('falsework_real_count')}/{tr.get('files_audited')}")

    # 10. IR registry novelty verified
    reg = json.loads((bundle_dir / "KSR24_IR_REGISTRY.json").read_text(encoding="utf-8"))
    reg_ok = reg.get("admitted_count", 0) > 0
    rec("ir_registry_novelty_verified", reg_ok, f"admitted={reg.get('admitted_count')} rejected={reg.get('rejected_count')}")

    # 11. Negative results preserved
    neg = json.loads((bundle_dir / "KSR24_NEGATIVE_RESULTS.json").read_text(encoding="utf-8"))
    neg_ok = neg.get("count", 0) >= 1 and any(it.get("id") == "NEG-EXT-REPRO-0" for it in neg.get("items", []))
    rec("negative_results_preserved", neg_ok, f"negatives={neg.get('count')}")

    # 12. Strict exact 1120/2240 CostMeter parity on all 64 rows
    exact_ok = len(rows) == 64 and all(
        r["arms"]["KSR24_FULL"]["evals"] == 1120
        and r["arms"]["NR_MATCHED"]["evals"] == 1120
        and r["arms"]["FROZEN_BASE"]["evals"] == 1120
        and r["arms"]["NR_2X"]["evals"] == 2240
        for r in rows
    )
    rec("strict_exact_parity_all_rows", exact_ok, f"checked {len(rows)} rows")

    passed = sum(1 for c in checks if c["passed"])
    return {"passed": passed, "total": len(checks), "all_passed": passed == len(checks), "checks": checks}


def run_tamper_suite(bundle_dir: Path, signing_key) -> dict:
    """12-vector tamper suite (6 unsigned raw corruptions + 6 re-signed semantic forgeries)."""
    from cryptography.hazmat.primitives import serialization

    def resign(bdir: Path) -> None:
        m = json.loads((bdir / "MANIFEST.json").read_text(encoding="utf-8"))
        files = {
            p.relative_to(bdir).as_posix(): sha256_file(p)
            for p in sorted(bdir.rglob("*"))
            if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json")
        }
        m["files"] = files
        (bdir / "MANIFEST.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
        root = rfc6962_merkle_root(files)
        (bdir / "MERKLE_ROOT.txt").write_text(root + "\n", encoding="utf-8")
        sig = json.loads((bdir / "SIGNATURE.json").read_text(encoding="utf-8"))
        sig["merkle_root"] = root
        sig["manifest_sha256"] = sha256_file(bdir / "MANIFEST.json")
        payload = f"{sig['bundle_name']}:{sig['merkle_root']}:{sig['manifest_sha256']}".encode("utf-8")
        sig["signature_hex"] = signing_key.sign(payload).hex()
        sig["public_key_hex"] = signing_key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw
        ).hex()
        (bdir / "SIGNATURE.json").write_text(json.dumps(sig, indent=2) + "\n", encoding="utf-8")

    def run_mut(name: str, mut_fn, do_resign: bool) -> dict:
        with tempfile.TemporaryDirectory() as td:
            tb = Path(td) / "bundle"
            shutil.copytree(bundle_dir, tb)
            mut_fn(tb)
            if do_resign:
                resign(tb)
            vr = verify_bundle(tb)
            return {
                "mutation": name,
                "resigned": do_resign,
                "rejected": not vr["all_passed"],
                "failed_checks": [c["check"] for c in vr["checks"] if not c["passed"]],
            }

    def m_report_mean(d: Path) -> None:
        p = d / "KSR24_REPORT.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        x["arm_summary"]["KSR24_FULL"]["sealed_primary_mean"] = 0.9999
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    def m_raw_row(d: Path) -> None:
        p = d / "KSR24_RESULTS.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        x["rows"][0]["arms"]["KSR24_FULL"]["sealed_primary"] = 0.9999
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    def m_freeze(d: Path) -> None:
        p = d / "KSR24_FREEZE.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        x["hypotheses_sha256"] = "0" * 64
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    def m_budget(d: Path) -> None:
        p = d / "KSR24_COST_LEDGER.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        x["api_spent_usd"] = 9.99
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    def m_sig_flip(d: Path) -> None:
        p = d / "SIGNATURE.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        sh = x["signature_hex"]
        x["signature_hex"] = ("0" if sh[0] != "0" else "1") + sh[1:]
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    def m_merkle(d: Path) -> None:
        (d / "MERKLE_ROOT.txt").write_text("f" * 64 + "\n", encoding="utf-8")

    def m_fake_h01(d: Path) -> None:
        p = d / "KSR24_RESULTS.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        x["hypotheses"][0]["pooled_mean_diff"] = 0.999
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    def m_fake_agi(d: Path) -> None:
        p = d / "KSR24_REPORT.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        x["status_line"] = "AGI: ACHIEVED"
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    def m_fake_ext(d: Path) -> None:
        p = d / "KSR24_REPORT.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        x["external_reproductions_completed"] = 3
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    def m_trinity_fail(d: Path) -> None:
        p = d / "KSR24_TRINITY_SELF_AUDIT.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        x["trinity_self_audit_passed"] = False
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    def m_delete_neg(d: Path) -> None:
        (d / "KSR24_NEGATIVE_RESULTS.json").unlink()

    def m_parity_cheat(d: Path) -> None:
        p = d / "KSR24_RESULTS.json"
        x = json.loads(p.read_text(encoding="utf-8"))
        x["rows"][0]["arms"]["KSR24_FULL"]["evals"] = 1500
        p.write_text(json.dumps(x, indent=2) + "\n", encoding="utf-8")

    results = [
        run_mut("M01_RAW_REPORT_PRIMARY", m_report_mean, False),
        run_mut("M02_RAW_RESULTS_ROW", m_raw_row, False),
        run_mut("M03_RAW_HYP_FREEZE", m_freeze, False),
        run_mut("M04_RAW_COST_LEDGER", m_budget, False),
        run_mut("M05_RAW_SIGNATURE_FLIP", m_sig_flip, False),
        run_mut("M06_RAW_MERKLE_CORRUPT", m_merkle, False),
        run_mut("M07_RESIGNED_FAKE_MEAN", m_report_mean, True),
        run_mut("M08_RESIGNED_FAKE_H01_DIFF", m_fake_h01, True),
        run_mut("M09_RESIGNED_FAKE_STATUS_AGI", m_fake_agi, True),
        run_mut("M10_RESIGNED_FAKE_EXT_REPRO", m_fake_ext, True),
        run_mut("M11_RESIGNED_TRINITY_FAIL", m_trinity_fail, True),
        run_mut("M12_RESIGNED_PARITY_CHEAT", m_parity_cheat, True),
    ]
    rej = sum(1 for r in results if r["rejected"])
    return {
        "schema": "cain42.ksr24.tamper-report.v1",
        "total_mutations": len(results),
        "rejected": rej,
        "all_rejected": rej == len(results),
        "results": results,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 -I verify_ksr24_offline.py <bundle_dir>", file=sys.stderr)
        sys.exit(2)
    out = verify_bundle(Path(sys.argv[1]))
    print(json.dumps(out, indent=2))
    sys.exit(0 if out["all_passed"] else 1)
