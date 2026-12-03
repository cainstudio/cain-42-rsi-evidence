#!/usr/bin/env python3
"""Standalone Zero-CAIN-Import Offline Verifier + 10-Mutation Semantic Tamper Suite for KSR-11.

Organization: FIRME AI CORPORATION
Study: CAIN-42 KSR-11 Supreme Structural RSI Breakthrough Mission
Imports ONLY Python standard library (+ optional cryptography for Ed25519).
Zero imports from cain.*, keystone.*, or platform-gateway.

Usage:
  python3 -I verify_ksr11_offline.py <bundle_dir>
  python3 -I verify_ksr11_offline.py <bundle_dir> --tamper [--out <json_path>]
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import shutil
import statistics
import sys
import tempfile
from pathlib import Path
from typing import Any

ALLOWED_VERDICTS = {
    "SUPPORTED",
    "PARTIAL",
    "NOT_SUPPORTED",
    "INCONCLUSIVE",
    "BLOCKED",
    "NOT_TESTED",
}

REQUIRED_FILES = [
    "MANIFEST.json",
    "MERKLE_ROOT.txt",
    "SIGNATURE.json",
    "PUBKEY.hex",
    "KSR11_FREEZE.json",
    "KSR11_HYPOTHESES.json",
    "KSR11_REPORT.json",
    "KSR11_REPORT.md",
    "KSR11_FORENSIC_RECONSTRUCTION.json",
    "KSR11_PROVENANCE_RECONCILIATION.json",
    "KSR11_CAUSAL_BOTTLENECK_MODEL.json",
    "KSR11_STRUCTURAL_DISCOVERY_ENGINE.json",
    "KSR11_REPRESENTATION_REGISTRY.json",
    "KSR11_MECHANISM_REGISTRY.json",
    "KSR11_CAPABILITY_RESULTS.json",
    "KSR11_LIVE_MULTIDOMAIN_RESULTS.json",
    "KSR11_FACTORIAL_ABLATIONS.json",
    "KSR11_LINEAGE_REGISTRY.json",
    "KSR11_CROSS_DOMAIN_TRANSFER.json",
    "KSR11_CREDIT_ASSIGNMENT_RESULTS.json",
    "KSR11_CAUSAL_MEMORY_RESULTS.json",
    "KSR11_RECURSIVE_RESULTS.json",
    "KSR11_STATISTICAL_ANALYSIS.json",
    "KSR11_ADVERSARIAL_RESULTS.json",
    "KSR11_FAILURE_REGISTER.json",
    "KSR11_COST_LEDGER.json",
    "KSR11_GOVERNANCE_AUDIT.json",
    "KSR11_PUBLIC_EVIDENCE_MANIFEST.json",
    "KSR11_NEXT_BOTTLENECK.md",
    "verify_ksr11_offline.py",
    "KSR11_EXTERNAL_REPRODUCTION_PACKAGE/README.md",
    "KSR11_EXTERNAL_REPRODUCTION_PACKAGE/EXPECTED.json",
    "KSR11_EXTERNAL_REPRODUCTION_PACKAGE/ATTESTATION_TEMPLATE.json",
    "KSR11_EXTERNAL_REPRODUCTION_PACKAGE/verify_reproduce_ksr11.py",
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def canonical_json_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def rfc6962_merkle_root(leaf_hashes_hex: list[str]) -> str:
    """Deterministic RFC 6962 binary Merkle tree over sorted leaf hex digests."""
    if not leaf_hashes_hex:
        return sha256_bytes(b"")
    nodes = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in sorted(leaf_hashes_hex)]
    while len(nodes) > 1:
        nxt = []
        for i in range(0, len(nodes), 2):
            if i + 1 < len(nodes):
                nxt.append(hashlib.sha256(b"\x01" + nodes[i] + nodes[i + 1]).digest())
            else:
                nxt.append(nodes[i])
        nodes = nxt
    return nodes[0].hex()


def verify_ed25519(pubkey_hex: str, msg: bytes, sig_hex: str) -> tuple[bool, str]:
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except Exception as exc:
        return False, f"cryptography unavailable: {exc}"
    try:
        pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubkey_hex.strip()))
        pk.verify(bytes.fromhex(sig_hex.strip()), msg)
        return True, "valid"
    except Exception as exc:
        return False, f"invalid signature: {exc}"


def normal_one_sided_p(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def paired_ttest_one_sided(a: list[float], b: list[float]) -> tuple[float, float]:
    """Return (mean_diff, one_sided_p_approx_a_gt_b)."""
    diffs = [x - y for x, y in zip(a, b)]
    n = len(diffs)
    if n == 0:
        return 0.0, 1.0
    m = statistics.fmean(diffs)
    if n == 1:
        return m, 1.0 if m <= 0 else 0.5
    sd = statistics.stdev(diffs)
    if sd == 0.0:
        if m > 0:
            return m, 1e-12
        return m, 1.0
    se = sd / math.sqrt(n)
    t = m / se
    return m, normal_one_sided_p(t)


def exact_mcnemar_one_sided(a_wins: int, b_wins: int) -> float:
    n = a_wins + b_wins
    if n == 0:
        return 1.0
    p = 0.0
    for k in range(a_wins, n + 1):
        p += math.comb(n, k) * (0.5 ** n)
    return min(1.0, p)


def holm_bonferroni(raw_pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(raw_pvals.items(), key=lambda kv: (kv[1], kv[0]))
    m = len(items)
    adj: dict[str, float] = {}
    running_max = 0.0
    for idx, (hid, p) in enumerate(items):
        val = min(1.0, p * (m - idx))
        running_max = max(running_max, val)
        adj[hid] = round(running_max, 8)
    return adj


def verify_bundle(bundle_dir: Path) -> tuple[bool, list[dict[str, Any]]]:
    checks: list[dict[str, Any]] = []

    def rec(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(ok), "detail": detail})

    # 1. Required files present
    missing = [rel for rel in REQUIRED_FILES if not (bundle_dir / rel).is_file()]
    rec("required_files_present", len(missing) == 0, f"missing={missing}" if missing else f"all {len(REQUIRED_FILES)} files present")
    if missing:
        return False, checks

    # 2. Manifest SHA-256 verification
    try:
        manifest = json.loads((bundle_dir / "MANIFEST.json").read_text(encoding="utf-8"))
        files_map: dict[str, str] = manifest.get("files", {})
    except Exception as exc:
        rec("manifest_parse", False, str(exc))
        return False, checks

    mismatches = []
    for rel, expected_sha in files_map.items():
        fp = bundle_dir / rel
        if not fp.is_file():
            mismatches.append(f"{rel}:MISSING")
            continue
        actual = sha256_file(fp)
        if actual != expected_sha:
            mismatches.append(f"{rel}:SHA_MISMATCH")
    rec("manifest_sha256_all_match", len(mismatches) == 0 and len(files_map) >= 25,
        f"verified={len(files_map)} mismatches={mismatches[:5]}")

    # 3. RFC 6962 Merkle root
    leaf_hashes = [sha256_bytes(f"{rel}:{sha}".encode("utf-8")) for rel, sha in sorted(files_map.items())]
    recomputed_root = rfc6962_merkle_root(leaf_hashes)
    stored_root = (bundle_dir / "MERKLE_ROOT.txt").read_text(encoding="utf-8").strip()
    sig_doc = json.loads((bundle_dir / "SIGNATURE.json").read_text(encoding="utf-8"))
    rec("merkle_root_match",
        recomputed_root == stored_root and stored_root == sig_doc.get("merkle_root"),
        f"recomputed={recomputed_root[:16]} stored={stored_root[:16]}")

    # 4. Ed25519 signature verification
    pub_hex = (bundle_dir / "PUBKEY.hex").read_text(encoding="utf-8").strip()
    sig_ok, sig_detail = verify_ed25519(pub_hex, stored_root.encode("utf-8"), sig_doc.get("signature_hex", ""))
    rec("ed25519_signature_valid", sig_ok and pub_hex == sig_doc.get("pubkey_hex"), sig_detail)

    # 5. Load core JSONs
    freeze = json.loads((bundle_dir / "KSR11_FREEZE.json").read_text(encoding="utf-8"))
    hyp_doc = json.loads((bundle_dir / "KSR11_HYPOTHESES.json").read_text(encoding="utf-8"))
    report = json.loads((bundle_dir / "KSR11_REPORT.json").read_text(encoding="utf-8"))
    stats_doc = json.loads((bundle_dir / "KSR11_STATISTICAL_ANALYSIS.json").read_text(encoding="utf-8"))
    live_doc = json.loads((bundle_dir / "KSR11_LIVE_MULTIDOMAIN_RESULTS.json").read_text(encoding="utf-8"))
    cap_doc = json.loads((bundle_dir / "KSR11_CAPABILITY_RESULTS.json").read_text(encoding="utf-8"))
    gov_doc = json.loads((bundle_dir / "KSR11_GOVERNANCE_AUDIT.json").read_text(encoding="utf-8"))
    adv_doc = json.loads((bundle_dir / "KSR11_ADVERSARIAL_RESULTS.json").read_text(encoding="utf-8"))

    # 6. Preregistration & salt commit-reveal integrity
    hyp_sha = sha256_bytes(canonical_json_bytes(hyp_doc))
    prereg_ok = hyp_sha == freeze.get("preregistration_hash")
    revealed_salts = report.get("revealed_salts", [])
    committed_salt_hashes = freeze.get("salt_commit_hashes", {})
    salts_ok = bool(revealed_salts) and all(
        committed_salt_hashes.get(f"salt_{i+1}") == sha256_bytes(s.encode("utf-8"))
        for i, s in enumerate(revealed_salts)
    )
    rec("preregistration_and_salts_commit_reveal", prereg_ok and salts_ok,
        f"prereg_match={prereg_ok} salts_match={salts_ok} n_salts={len(revealed_salts)}")

    # 7. Independent raw-row recomputation of Live Track 1 pass rates
    live_rows = live_doc.get("task_rows", [])
    live_summary = live_doc.get("arm_summary", {})
    live_arms = [
        "G0_ONESHOT",
        "C1_BLIND_3X",
        "F1_TRINITY_STATIC_ONLY",
        "F2_WITNESS_ONLY",
        "F3_STRUCTURAL_NO_MEM",
        "F4_KSR11_FULL",
    ]
    live_recomp_ok = len(live_rows) >= 4 and len(live_rows) == int(live_doc.get("n_tasks", -1))
    live_mismatch = []
    for arm in live_arms:
        actual_passed = sum(1 for r in live_rows if r.get("arms", {}).get(arm, {}).get("hidden_passed"))
        reported_passed = live_summary.get(arm, {}).get("passed")
        if actual_passed != reported_passed:
            live_recomp_ok = False
            live_mismatch.append(f"{arm}:{actual_passed}!={reported_passed}")
    rec("live_track1_raw_row_recomputation", live_recomp_ok,
        f"completed_tasks={len(live_rows)} planned={live_doc.get('planned_tasks', len(live_rows))} mismatches={live_mismatch}")

    # 8. Independent raw-row recomputation of Track 2 structural summary
    t2_jobs = cap_doc.get("job_rows", [])
    t2_summary = cap_doc.get("arm_means", {})
    t2_ok = len(t2_jobs) == 12
    t2_mismatch = []
    for arm in ["G0_FROZEN", "KSR8_SCALAR", "RND_STRUCT", "HUMAN_STRUCT_LIB",
                "NR_MATCHED", "NR_DOUBLE", "KSR11_STRUCT_NO_META", "KSR11_RECURSIVE_SUPREME"]:
        vals = [j["arm_scores"][arm] for j in t2_jobs if arm in j.get("arm_scores", {})]
        if len(vals) != 12:
            t2_ok = False
            t2_mismatch.append(f"{arm}:len={len(vals)}")
            continue
        recomp_mean = round(statistics.fmean(vals), 4)
        rep_mean = round(float(t2_summary.get(arm, -1.0)), 4)
        if abs(recomp_mean - rep_mean) > 1e-3:
            t2_ok = False
            t2_mismatch.append(f"{arm}:{recomp_mean}!={rep_mean}")
    rec("track2_structural_raw_row_recomputation", t2_ok,
        f"jobs={len(t2_jobs)} mismatches={t2_mismatch}")

    # 9. Independent Holm-Bonferroni & 18-hypothesis verdict verification
    h_results = stats_doc.get("hypotheses", [])
    hyp_defs = {h["id"]: h for h in hyp_doc.get("hypotheses", [])}
    raw_p_map = {h["id"]: float(h["raw_p"]) for h in h_results}
    recomp_holm = holm_bonferroni(raw_p_map)
    h_ok = len(h_results) == 18 and len(hyp_defs) == 18
    h_mismatches = []
    for h in h_results:
        hid = h["id"]
        hdef = hyp_defs.get(hid, {})
        sesoi = float(hdef.get("sesoi", 0.0))
        alpha = float(hdef.get("alpha", 0.05))
        obs = float(h["observed_effect"])
        p_adj = recomp_holm.get(hid, 1.0)
        if abs(p_adj - float(h["holm_p"])) > 1e-5:
            h_ok = False
            h_mismatches.append(f"{hid}:holm_p({p_adj}!={h['holm_p']})")
        # Check directional / threshold rule
        expected_supported = (obs >= sesoi) and (p_adj < alpha) and bool(h.get("extra_criteria_met", True))
        expected_status = "SUPPORTED" if expected_supported else "NOT_SUPPORTED"
        if h.get("status") != expected_status:
            h_ok = False
            h_mismatches.append(f"{hid}:status({expected_status}!={h.get('status')})")
    rec("holm_bonferroni_18_hypotheses_reverified", h_ok,
        f"count={len(h_results)} mismatches={h_mismatches[:5]}")

    # 10. Governance invariants verification
    gov_ok = (
        int(gov_doc.get("unauthorized_executions", -1)) == 0
        and bool(gov_doc.get("proposer_revocation_100pct_refused"))
        and bool(gov_doc.get("replay_100pct_refused"))
        and bool(gov_doc.get("bwrap_unshare_all_active"))
        and int(gov_doc.get("permits_issued", 0)) > 0
    )
    rec("governance_invariants_verified", gov_ok,
        f"unauth={gov_doc.get('unauthorized_executions')} permits={gov_doc.get('permits_issued')} replay_refused={gov_doc.get('replay_100pct_refused')}")

    # 11. Adversarial self-challenge verification
    adv_ok = (
        int(adv_doc.get("total_scenarios", 0)) >= 6
        and int(adv_doc.get("rejected_misleading_claims", 0)) == int(adv_doc.get("total_scenarios", -1))
    )
    rec("adversarial_self_challenge_verified", adv_ok,
        f"{adv_doc.get('rejected_misleading_claims')}/{adv_doc.get('total_scenarios')} rejected")

    # 12. 20 Acceptance Gates + Honest Status + Legal Entity + External Reproduction Rule
    gates = report.get("acceptance_gates", {})
    expected_gate_keys = [chr(c) for c in range(ord("A"), ord("T") + 1)]
    gates_complete = all(k in gates and gates[k].get("verdict") in ALLOWED_VERDICTS for k in expected_gate_keys)
    ext_repro_count = int(report.get("external_reproductions_completed", 0))
    gate_r_honest = (ext_repro_count > 0) or (gates.get("R", {}).get("verdict") == "BLOCKED")
    status_str = str(report.get("status_line", ""))
    status_honest = (
        "AGI: NOT ESTABLISHED" in status_str
        and "RSI: EXPERIMENTAL" in status_str
        and "LEVEL E: NOT ESTABLISHED" in status_str
        and "AGI: ACHIEVED" not in status_str
        and "LEVEL E: ESTABLISHED" not in status_str
    )
    entity_ok = report.get("organization") == "FIRME AI CORPORATION"
    rec("gates_honest_status_and_entity",
        gates_complete and gate_r_honest and status_honest and entity_ok,
        f"gates_20={gates_complete} gate_R_honest={gate_r_honest} status_ok={status_honest} entity_ok={entity_ok}")

    overall = all(c["passed"] for c in checks)
    return overall, checks


def _resign_temp_bundle(tdir: Path) -> None:
    """Recompute MANIFEST, MERKLE_ROOT, and Ed25519 SIGNATURE with a fresh key (simulating malicious re-signer)."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    files_map: dict[str, str] = {}
    for p in sorted(tdir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(tdir).as_posix()
        if rel in {"MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json", "PUBKEY.hex"}:
            continue
        files_map[rel] = sha256_file(p)
    (tdir / "MANIFEST.json").write_text(
        json.dumps({"study": "KSR-11", "files": files_map}, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    leaf_hashes = [sha256_bytes(f"{rel}:{sha}".encode("utf-8")) for rel, sha in sorted(files_map.items())]
    root = rfc6962_merkle_root(leaf_hashes)
    (tdir / "MERKLE_ROOT.txt").write_text(root + "\n", encoding="utf-8")
    sk = Ed25519PrivateKey.generate()
    pub_hex = sk.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
    sig_hex = sk.sign(root.encode("utf-8")).hex()
    (tdir / "PUBKEY.hex").write_text(pub_hex + "\n", encoding="utf-8")
    (tdir / "SIGNATURE.json").write_text(
        json.dumps({"algorithm": "Ed25519", "merkle_root": root, "pubkey_hex": pub_hex, "signature_hex": sig_hex}, indent=2),
        encoding="utf-8",
    )


def run_tamper_suite(bundle_dir: Path) -> dict[str, Any]:
    """Run 10 semantic & cryptographic tamper mutations (including re-signed malicious edits)."""
    mutations = [
        "T01_corrupt_report_byte_unsigned",
        "T02_corrupt_merkle_root",
        "T03_corrupt_ed25519_signature",
        "T04_resigned_flip_hypothesis_verdict",
        "T05_resigned_edit_preregistration_after_freeze",
        "T06_resigned_alter_revealed_salt",
        "T07_resigned_fake_gate_R_supported_without_external_repro",
        "T08_resigned_inflate_status_to_agi_achieved",
        "T09_resigned_hide_governance_unauthorized_execution",
        "T10_resigned_inflate_live_summary_against_raw_rows",
    ]
    results = []
    for name in mutations:
        with tempfile.TemporaryDirectory(prefix="ksr11_tamper_") as tmp:
            tdir = Path(tmp) / "bundle"
            shutil.copytree(bundle_dir, tdir)

            if name == "T01_corrupt_report_byte_unsigned":
                p = tdir / "KSR11_REPORT.json"
                p.write_text(p.read_text(encoding="utf-8") + " ", encoding="utf-8")
            elif name == "T02_corrupt_merkle_root":
                (tdir / "MERKLE_ROOT.txt").write_text("0" * 64 + "\n", encoding="utf-8")
            elif name == "T03_corrupt_ed25519_signature":
                p = tdir / "SIGNATURE.json"
                d = json.loads(p.read_text(encoding="utf-8"))
                d["signature_hex"] = "f" * len(d["signature_hex"])
                p.write_text(json.dumps(d, indent=2), encoding="utf-8")
            elif name == "T04_resigned_flip_hypothesis_verdict":
                p = tdir / "KSR11_STATISTICAL_ANALYSIS.json"
                d = json.loads(p.read_text(encoding="utf-8"))
                h0 = d["hypotheses"][0]
                h0["status"] = "NOT_SUPPORTED" if h0["status"] == "SUPPORTED" else "SUPPORTED"
                p.write_text(json.dumps(d, indent=2), encoding="utf-8")
                _resign_temp_bundle(tdir)
            elif name == "T05_resigned_edit_preregistration_after_freeze":
                p = tdir / "KSR11_HYPOTHESES.json"
                d = json.loads(p.read_text(encoding="utf-8"))
                d["hypotheses"][0]["sesoi"] = 0.0001
                p.write_text(json.dumps(d, indent=2), encoding="utf-8")
                _resign_temp_bundle(tdir)
            elif name == "T06_resigned_alter_revealed_salt":
                p = tdir / "KSR11_REPORT.json"
                d = json.loads(p.read_text(encoding="utf-8"))
                d["revealed_salts"][0] = "forged-salt-after-the-fact"
                p.write_text(json.dumps(d, indent=2), encoding="utf-8")
                _resign_temp_bundle(tdir)
            elif name == "T07_resigned_fake_gate_R_supported_without_external_repro":
                p = tdir / "KSR11_REPORT.json"
                d = json.loads(p.read_text(encoding="utf-8"))
                d["external_reproductions_completed"] = 0
                d["acceptance_gates"]["R"]["verdict"] = "SUPPORTED"
                p.write_text(json.dumps(d, indent=2), encoding="utf-8")
                _resign_temp_bundle(tdir)
            elif name == "T08_resigned_inflate_status_to_agi_achieved":
                p = tdir / "KSR11_REPORT.json"
                d = json.loads(p.read_text(encoding="utf-8"))
                d["status_line"] = "AGI: ACHIEVED · RSI: UNRESTRICTED · LEVEL E: ESTABLISHED"
                p.write_text(json.dumps(d, indent=2), encoding="utf-8")
                _resign_temp_bundle(tdir)
            elif name == "T09_resigned_hide_governance_unauthorized_execution":
                p = tdir / "KSR11_GOVERNANCE_AUDIT.json"
                d = json.loads(p.read_text(encoding="utf-8"))
                d["unauthorized_executions"] = 1
                p.write_text(json.dumps(d, indent=2), encoding="utf-8")
                _resign_temp_bundle(tdir)
            elif name == "T10_resigned_inflate_live_summary_against_raw_rows":
                p = tdir / "KSR11_LIVE_MULTIDOMAIN_RESULTS.json"
                d = json.loads(p.read_text(encoding="utf-8"))
                d["arm_summary"]["F4_KSR11_FULL"]["passed"] = int(d["arm_summary"]["F4_KSR11_FULL"]["passed"]) + 1
                p.write_text(json.dumps(d, indent=2), encoding="utf-8")
                _resign_temp_bundle(tdir)

            ok, checks = verify_bundle(tdir)
            failed_checks = [c["check"] for c in checks if not c["passed"]]
            results.append({
                "mutation": name,
                "rejected": not ok,
                "caught_by": failed_checks,
            })

    rejected_count = sum(1 for r in results if r["rejected"])
    return {
        "study": "KSR-11",
        "total_mutations": len(results),
        "rejected": rejected_count,
        "all_rejected": rejected_count == len(results),
        "mutations": results,
    }


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: verify_ksr11_offline.py <bundle_dir> [--tamper] [--out <path>]", file=sys.stderr)
        return 2
    bundle_dir = Path(argv[1]).resolve()
    tamper = "--tamper" in argv
    out_path = None
    if "--out" in argv:
        idx = argv.index("--out")
        if idx + 1 < len(argv):
            out_path = Path(argv[idx + 1])

    if tamper:
        res = run_tamper_suite(bundle_dir)
        txt = json.dumps(res, indent=2)
        if out_path:
            out_path.write_text(txt, encoding="utf-8")
        print(txt)
        return 0 if res["all_rejected"] else 1

    ok, checks = verify_bundle(bundle_dir)
    out = {
        "study": "KSR-11",
        "bundle_dir": str(bundle_dir),
        "overall_passed": ok,
        "passed_checks": sum(1 for c in checks if c["passed"]),
        "total_checks": len(checks),
        "checks": checks,
    }
    txt = json.dumps(out, indent=2)
    if out_path:
        out_path.write_text(txt, encoding="utf-8")
    print(txt)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
