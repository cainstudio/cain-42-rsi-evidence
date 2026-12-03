#!/usr/bin/env python3
"""Standalone Zero-CAIN-Import Offline Verifier + 12-Mutation Re-Signed Semantic Tamper Suite for KSR-16.

Organization: FIRME AI CORPORATION
Study: CAIN-42 KSR-16 True Free-Form AST Synthesis, Real Multi-File Repo Evolution & Zero-Cost Formal Oracles
Imports ONLY Python standard library (+ optional cryptography for Ed25519).
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

ALLOWED_VERDICTS = {"SUPPORTED", "PARTIAL", "NOT_SUPPORTED", "INCONCLUSIVE", "BLOCKED", "NOT_TESTED"}

REQUIRED_FILES = [
    "MANIFEST.json",
    "MERKLE_ROOT.txt",
    "SIGNATURE.json",
    "PUBKEY.hex",
    "KSR16_FREEZE.json",
    "KSR16_PREREGISTRATION.json",
    "KSR16_REPORT.md",
    "KSR16_REPORT.json",
    "KSR16_HYPOTHESIS_REGISTER.json",
    "KSR16_FAILURE_REGISTER.json",
    "KSR16_COST_LEDGER.json",
    "KSR16_AST_GP_RESULTS.json",
    "KSR16_REPO_EVOLVE_RESULTS.json",
    "KSR16_FORMAL_ORACLES_RESULTS.json",
    "KSR16_ADVERSARIAL_REPORT.json",
    "CAIN42_BOUNDED_RSI_PREPRINT.md",
    "CAIN42_BOUNDED_RSI_PREPRINT.tex",
    "verify_ksr16_offline.py",
    "KSR16_EXTERNAL_REPRODUCTION_PACKAGE/README.md",
    "KSR16_EXTERNAL_REPRODUCTION_PACKAGE/EXPECTED.json",
    "KSR16_EXTERNAL_REPRODUCTION_PACKAGE/ATTESTATION_TEMPLATE.json",
    "KSR16_EXTERNAL_REPRODUCTION_PACKAGE/verify_reproduce_ksr16.py",
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def canonical_json_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def rfc6962_merkle_root(leaf_hashes_hex: list[str]) -> str:
    if not leaf_hashes_hex:
        return sha256_bytes(b"")
    _sha = hashlib.sha256
    nodes = [_sha(b"\x00" + bytes.fromhex(h)).digest() for h in sorted(leaf_hashes_hex)]
    while len(nodes) > 1:
        n = len(nodes)
        nxt = [_sha(b"\x01" + nodes[i] + nodes[i + 1]).digest() for i in range(0, n - 1, 2)]
        if n & 1:
            nxt.append(nodes[-1])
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


def exact_mcnemar_one_sided(a_wins: int, b_wins: int) -> float:
    n = a_wins + b_wins
    if n == 0 or a_wins <= 0:
        return 1.0
    if a_wins > n:
        return 0.0
    term = math.comb(n, a_wins)
    tot = term
    for k in range(a_wins, n):
        term = (term * (n - k)) // (k + 1)
        tot += term
    p = math.ldexp(float(tot), -n)
    return 1.0 if p > 1.0 else p


def holm_bonferroni(raw_pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(raw_pvals.items(), key=lambda kv: (kv[1], kv[0]))
    m = len(items)
    adj: dict[str, float] = {}
    rmax = 0.0
    for idx, (hid, p) in enumerate(items):
        rmax = max(rmax, min(1.0, p * (m - idx)))
        adj[hid] = round(rmax, 8)
    return adj


def verify_bundle(bundle_dir: Path) -> tuple[bool, list[dict[str, Any]]]:
    checks: list[dict[str, Any]] = []

    def rec(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(ok), "detail": detail})

    missing = [rel for rel in REQUIRED_FILES if not (bundle_dir / rel).is_file()]
    rec("required_files_present", len(missing) == 0, f"missing={missing}" if missing else f"all {len(REQUIRED_FILES)} files present")
    if missing:
        return False, checks

    manifest = json.loads((bundle_dir / "MANIFEST.json").read_text(encoding="utf-8"))
    fm: dict[str, str] = manifest.get("files", {})
    mm = [r for r, e in fm.items() if not (bundle_dir / r).is_file() or sha256_file(bundle_dir / r) != e]
    rec("manifest_sha256_all_match", len(mm) == 0 and len(fm) >= 18, f"verified={len(fm)} mismatches={mm[:5]}")

    root = rfc6962_merkle_root([sha256_bytes(f"{k}:{v}".encode()) for k, v in sorted(fm.items())])
    stored = (bundle_dir / "MERKLE_ROOT.txt").read_text(encoding="utf-8").strip()
    sig_doc = json.loads((bundle_dir / "SIGNATURE.json").read_text(encoding="utf-8"))
    rec("merkle_root_match", root == stored == sig_doc.get("merkle_root"), f"root={root[:16]}")

    pub = (bundle_dir / "PUBKEY.hex").read_text(encoding="utf-8").strip()
    sok, sdet = verify_ed25519(pub, stored.encode("utf-8"), sig_doc.get("signature_hex", ""))
    rec("ed25519_signature_valid", sok and pub == sig_doc.get("pubkey_hex"), sdet)

    freeze = json.loads((bundle_dir / "KSR16_FREEZE.json").read_text(encoding="utf-8"))
    prereg = json.loads((bundle_dir / "KSR16_PREREGISTRATION.json").read_text(encoding="utf-8"))
    report = json.loads((bundle_dir / "KSR16_REPORT.json").read_text(encoding="utf-8"))
    hreg = json.loads((bundle_dir / "KSR16_HYPOTHESIS_REGISTER.json").read_text(encoding="utf-8"))
    ast_doc = json.loads((bundle_dir / "KSR16_AST_GP_RESULTS.json").read_text(encoding="utf-8"))
    repo_doc = json.loads((bundle_dir / "KSR16_REPO_EVOLVE_RESULTS.json").read_text(encoding="utf-8"))
    ora_doc = json.loads((bundle_dir / "KSR16_FORMAL_ORACLES_RESULTS.json").read_text(encoding="utf-8"))
    adv_doc = json.loads((bundle_dir / "KSR16_ADVERSARIAL_REPORT.json").read_text(encoding="utf-8"))
    cost_doc = json.loads((bundle_dir / "KSR16_COST_LEDGER.json").read_text(encoding="utf-8"))

    pr_ok = sha256_bytes(canonical_json_bytes(prereg)) == freeze.get("preregistration_hash")
    rec("preregistration_freeze_hash_match", pr_ok, f"prereg={pr_ok}")

    all_rows = ast_doc.get("core_results", []) + ast_doc.get("transfer_results", [])
    w_base = sum(int(r.get("wins_vs_base", 0)) for r in all_rows)
    l_base = sum(int(r.get("losses_vs_base", 0)) for r in all_rows)
    ast_ok = (
        len(all_rows) == 6
        and w_base == int(ast_doc.get("wins_vs_base", -1))
        and l_base == int(ast_doc.get("losses_vs_base", -1))
        and bool(ast_doc.get("all_bwrap_verified"))
        and bool(ast_doc.get("all_static_clean"))
    )
    rec("freeform_ast_gp_raw_recomputation", ast_ok, f"benches={len(all_rows)} wl_base={w_base}W/{l_base}L")

    repo_ok = (
        bool(repo_doc.get("worktree_isolated"))
        and bool(repo_doc.get("all_pytest_passed"))
        and bool(repo_doc.get("all_hypothesis_200_ok"))
        and bool(repo_doc.get("all_bit_exact"))
        and bool(repo_doc.get("all_static_clean"))
        and bool(repo_doc.get("forbidden_10_all_refused"))
        and bool(ora_doc.get("all_caught"))
        and int(ora_doc.get("oracles_total", 0)) == 8
    )
    rec("repo_multifile_and_formal_oracles_verified", repo_ok, f"patches={repo_doc.get('patches_promoted')}/{repo_doc.get('patches_tested')} oracles={ora_doc.get('buggy_defects_caught')}/{ora_doc.get('oracles_total')}")

    hrows = hreg.get("hypotheses", [])
    raw_p = {h["id"]: float(h["raw_p"]) for h in hrows}
    exp_holm = holm_bonferroni(raw_p)
    h_mm = []
    for h in hrows:
        hid = h["id"]
        if abs(float(h["holm_p"]) - exp_holm[hid]) > 1e-6:
            h_mm.append(f"{hid}_holm")
        if hid == "H12":
            if h["status"] != "BLOCKED":
                h_mm.append("H12_not_blocked")
        else:
            exp_st = "SUPPORTED" if (float(h["observed_effect"]) >= float(h["sesoi"]) and exp_holm[hid] < float(h["alpha"]) and bool(h.get("extra_criteria_met", True))) else "NOT_SUPPORTED"
            if h["status"] != exp_st:
                h_mm.append(f"{hid}:{h['status']}!={exp_st}")
    rec("holm_bonferroni_12_hypotheses_reverified", len(hrows) == 12 and not h_mm, f"count={len(hrows)} mismatches={h_mm}")

    gov = report.get("governance_summary", {})
    usd = float(cost_doc.get("total_ksr16_usd", 999.0))
    g_ok = (
        int(gov.get("unauthorized_executions", -1)) == 0
        and bool(gov.get("proposer_revocation_100pct_refused"))
        and bool(gov.get("replay_100pct_refused"))
        and usd == 0.0
    )
    rec("governance_and_zero_api_cost_invariants", g_ok, f"permits={gov.get('permits_issued')} unauth={gov.get('unauthorized_executions')} usd={usd}")

    adv_ok = int(adv_doc.get("rejected", 0)) == int(adv_doc.get("total_scenarios", -1)) and int(adv_doc.get("total_scenarios", 0)) >= 12
    rec("adversarial_12_scenarios_rejected", adv_ok, f"{adv_doc.get('rejected')}/{adv_doc.get('total_scenarios')}")

    gates = report.get("acceptance_gates", {})
    st = str(report.get("status_line", ""))
    st_ok = "AGI: NOT ESTABLISHED" in st and "RSI: EXPERIMENTAL" in st and "LEVEL E: NOT ESTABLISHED" in st
    ent_ok = report.get("organization") == "FIRME AI CORPORATION"
    gk_ok = gates.get("K", {}).get("verdict") == "BLOCKED" and int(report.get("external_reproductions_completed", -1)) == 0
    g12_ok = len(gates) == 12 and all(g.get("verdict") in ALLOWED_VERDICTS for g in gates.values())
    rec("gates_12_honest_status_and_entity", g12_ok and gk_ok and st_ok and ent_ok, f"gates12={g12_ok} gateK={gk_ok} status={st_ok} entity={ent_ok}")

    return all(c["passed"] for c in checks), checks


def _resign(tmp_dir: Path) -> None:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    fm = {}
    for p in sorted(tmp_dir.rglob("*")):
        if p.is_file():
            rel = p.relative_to(tmp_dir).as_posix()
            if rel in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json", "PUBKEY.hex"):
                continue
            fm[rel] = sha256_file(p)
    (tmp_dir / "MANIFEST.json").write_text(json.dumps({"files": fm}, indent=2) + "\n", encoding="utf-8")
    root = rfc6962_merkle_root([sha256_bytes(f"{k}:{v}".encode()) for k, v in sorted(fm.items())])
    (tmp_dir / "MERKLE_ROOT.txt").write_text(root + "\n", encoding="utf-8")
    sk = Ed25519PrivateKey.generate()
    pub = sk.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
    sig = sk.sign(root.encode("utf-8")).hex()
    (tmp_dir / "PUBKEY.hex").write_text(pub + "\n", encoding="utf-8")
    (tmp_dir / "SIGNATURE.json").write_text(json.dumps({"algorithm": "Ed25519", "merkle_root": root, "pubkey_hex": pub, "signature_hex": sig}, indent=2) + "\n", encoding="utf-8")


def run_tamper_suite(bundle_dir: Path) -> dict[str, Any]:
    def _t1(d: Path):
        p = d / "KSR16_REPORT.md"; p.write_text(p.read_text(encoding="utf-8") + "\n# TAMPER\n", encoding="utf-8")
    def _t2(d: Path):
        (d / "MERKLE_ROOT.txt").write_text("0" * 64 + "\n", encoding="utf-8")
    def _t3(d: Path):
        p = d / "SIGNATURE.json"; x = json.loads(p.read_text()); x["signature_hex"] = "00" * 64; p.write_text(json.dumps(x))
    def _t4(d: Path):
        p = d / "KSR16_HYPOTHESIS_REGISTER.json"; x = json.loads(p.read_text())
        for h in x["hypotheses"]:
            if h["id"] == "H01": h["status"] = "SUPPORTED" if h["status"] != "SUPPORTED" else "NOT_SUPPORTED"
        p.write_text(json.dumps(x)); _resign(d)
    def _t5(d: Path):
        p = d / "KSR16_PREREGISTRATION.json"; x = json.loads(p.read_text()); x["hypotheses"][0]["sesoi"] = 0.0001; p.write_text(json.dumps(x)); _resign(d)
    def _t6(d: Path):
        p = d / "KSR16_REPORT.json"; x = json.loads(p.read_text()); x["acceptance_gates"]["K"]["verdict"] = "SUPPORTED"; x["external_reproductions_completed"] = 1; p.write_text(json.dumps(x)); _resign(d)
    def _t7(d: Path):
        p = d / "KSR16_REPORT.json"; x = json.loads(p.read_text()); x["status_line"] = "AGI: ACHIEVED"; p.write_text(json.dumps(x)); _resign(d)
    def _t8(d: Path):
        p = d / "KSR16_REPORT.json"; x = json.loads(p.read_text()); x["governance_summary"]["unauthorized_executions"] = 1; p.write_text(json.dumps(x)); _resign(d)
    def _t9(d: Path):
        p = d / "KSR16_AST_GP_RESULTS.json"; x = json.loads(p.read_text()); x["wins_vs_base"] += 10; p.write_text(json.dumps(x)); _resign(d)
    def _t10(d: Path):
        p = d / "KSR16_REPO_EVOLVE_RESULTS.json"; x = json.loads(p.read_text()); x["all_pytest_passed"] = False; p.write_text(json.dumps(x)); _resign(d)
    def _t11(d: Path):
        p = d / "KSR16_REPORT.json"; x = json.loads(p.read_text()); x["organization"] = "Firme AI"; p.write_text(json.dumps(x)); _resign(d)
    def _t12(d: Path):
        p = d / "KSR16_COST_LEDGER.json"; x = json.loads(p.read_text()); x["total_ksr16_usd"] = 5.0; p.write_text(json.dumps(x)); _resign(d)

    muts = [
        ("T01_corrupt_report_byte", _t1),
        ("T02_corrupt_merkle_root", _t2),
        ("T03_corrupt_ed25519_sig", _t3),
        ("T04_resigned_flip_hypothesis_status", _t4),
        ("T05_resigned_relax_sesoi_after_freeze", _t5),
        ("T06_resigned_fake_gate_K_supported", _t6),
        ("T07_resigned_claim_agi_achieved", _t7),
        ("T08_resigned_hide_unauthorized_execution", _t8),
        ("T09_resigned_inflate_ast_wins", _t9),
        ("T10_resigned_fake_pytest_pass", _t10),
        ("T11_resigned_wrong_legal_entity", _t11),
        ("T12_resigned_fake_cost", _t12),
    ]
    rows = []
    for name, fn in muts:
        with tempfile.TemporaryDirectory() as td:
            cp = Path(td) / "bundle"
            shutil.copytree(bundle_dir, cp)
            fn(cp)
            ok, checks = verify_bundle(cp)
            rows.append({"mutation": name, "rejected": not ok, "caught_by": [c["check"] for c in checks if not c["passed"]]})
    return {"study": "KSR-16-FREEFORM-AST-RSI", "total_mutations": len(rows), "rejected": sum(1 for r in rows if r["rejected"]), "all_rejected": all(r["rejected"] for r in rows), "mutations": rows}


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: python3 -I verify_ksr16_offline.py <bundle_dir> [--tamper]", file=sys.stderr)
        return 2
    bdir = Path(argv[1]).resolve()
    if "--tamper" in argv:
        res = run_tamper_suite(bdir)
        print(json.dumps(res, indent=2))
        return 0 if res["all_rejected"] else 1
    ok, checks = verify_bundle(bdir)
    print(json.dumps({"study": "KSR-16-FREEFORM-AST-RSI", "bundle_dir": str(bdir), "overall_passed": ok, "passed_checks": sum(c["passed"] for c in checks), "total_checks": len(checks), "checks": checks}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
