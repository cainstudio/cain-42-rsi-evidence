#!/usr/bin/env python3
"""Standalone Zero-CAIN-Import Offline Verifier + 12-Mutation Semantic Tamper Suite for KSR-12.

Organization: FIRME AI CORPORATION
Study: CAIN-42 KSR-12 Supreme Recursive Discovery & Compounding Breakthrough Mission
Imports ONLY Python standard library (+ optional cryptography for Ed25519).
Zero imports from cain.*, keystone.*, or platform-gateway.

Usage:
  python3 -I verify_ksr12_offline.py <bundle_dir>
  python3 -I verify_ksr12_offline.py <bundle_dir> --tamper [--out <json_path>]
"""
from __future__ import annotations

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
    "KSR12_FREEZE.json",
    "KSR12_PREREGISTRATION.json",
    "KSR12_REPORT.md",
    "KSR12_REPORT.json",
    "KSR12_HYPOTHESIS_REGISTER.json",
    "KSR12_FAILURE_REGISTER.json",
    "KSR12_COST_LEDGER.json",
    "KSR12_GENERATION_LEDGER.json",
    "KSR12_MECHANISM_REGISTRY.json",
    "KSR12_CAUSAL_MEMORY.json",
    "KSR12_TRANSFER_RESULTS.json",
    "KSR12_LIVE_ANTHROPIC_RESULTS.json",
    "KSR12_ADVERSARIAL_REPORT.json",
    "KSR12_PHASE0_FORENSIC_KSR11.json",
    "KSR12_NEXT_BOTTLENECK.md",
    "verify_ksr12_offline.py",
    "KSR12_EXTERNAL_REPRODUCTION_PACKAGE/README.md",
    "KSR12_EXTERNAL_REPRODUCTION_PACKAGE/EXPECTED.json",
    "KSR12_EXTERNAL_REPRODUCTION_PACKAGE/ATTESTATION_TEMPLATE.json",
    "KSR12_EXTERNAL_REPRODUCTION_PACKAGE/verify_reproduce_ksr12.py",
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
    diffs = [x - y for x, y in zip(a, b)]
    n = len(diffs)
    if n == 0:
        return 0.0, 1.0
    m = statistics.fmean(diffs)
    if n == 1:
        return m, 1.0 if m <= 0 else 0.5
    sd = statistics.stdev(diffs)
    if sd == 0.0:
        return (m, 1e-12) if m > 0 else (m, 1.0)
    return m, normal_one_sided_p(m / (sd / math.sqrt(n)))


def exact_mcnemar_one_sided(a_wins: int, b_wins: int) -> float:
    n = a_wins + b_wins
    if n == 0:
        return 1.0
    return min(1.0, sum(math.comb(n, k) * (0.5 ** n) for k in range(a_wins, n + 1)))


def holm_bonferroni(raw_pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(raw_pvals.items(), key=lambda kv: (kv[1], kv[0]))
    m = len(items)
    adj: dict[str, float] = {}
    running_max = 0.0
    for idx, (hid, p) in enumerate(items):
        running_max = max(running_max, min(1.0, p * (m - idx)))
        adj[hid] = round(running_max, 8)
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
    files_map: dict[str, str] = manifest.get("files", {})
    mismatches = [
        rel for rel, exp in files_map.items()
        if not (bundle_dir / rel).is_file() or sha256_file(bundle_dir / rel) != exp
    ]
    rec("manifest_sha256_all_match", len(mismatches) == 0 and len(files_map) >= 20, f"verified={len(files_map)} mismatches={mismatches[:5]}")

    leaf_hashes = [sha256_bytes(f"{rel}:{sha}".encode("utf-8")) for rel, sha in sorted(files_map.items())]
    recomputed_root = rfc6962_merkle_root(leaf_hashes)
    stored_root = (bundle_dir / "MERKLE_ROOT.txt").read_text(encoding="utf-8").strip()
    sig_doc = json.loads((bundle_dir / "SIGNATURE.json").read_text(encoding="utf-8"))
    rec("merkle_root_match", recomputed_root == stored_root == sig_doc.get("merkle_root"), f"root={recomputed_root[:16]}")

    pub_hex = (bundle_dir / "PUBKEY.hex").read_text(encoding="utf-8").strip()
    sig_ok, sig_detail = verify_ed25519(pub_hex, stored_root.encode("utf-8"), sig_doc.get("signature_hex", ""))
    rec("ed25519_signature_valid", sig_ok and pub_hex == sig_doc.get("pubkey_hex"), sig_detail)

    freeze = json.loads((bundle_dir / "KSR12_FREEZE.json").read_text(encoding="utf-8"))
    prereg = json.loads((bundle_dir / "KSR12_PREREGISTRATION.json").read_text(encoding="utf-8"))
    report = json.loads((bundle_dir / "KSR12_REPORT.json").read_text(encoding="utf-8"))
    hreg = json.loads((bundle_dir / "KSR12_HYPOTHESIS_REGISTER.json").read_text(encoding="utf-8"))
    live_doc = json.loads((bundle_dir / "KSR12_LIVE_ANTHROPIC_RESULTS.json").read_text(encoding="utf-8"))
    gen_doc = json.loads((bundle_dir / "KSR12_GENERATION_LEDGER.json").read_text(encoding="utf-8"))
    adv_doc = json.loads((bundle_dir / "KSR12_ADVERSARIAL_REPORT.json").read_text(encoding="utf-8"))
    cost_doc = json.loads((bundle_dir / "KSR12_COST_LEDGER.json").read_text(encoding="utf-8"))

    # Preregistration & salt commit-reveal
    prereg_ok = sha256_bytes(canonical_json_bytes(prereg)) == freeze.get("preregistration_hash")
    salts = report.get("revealed_salts", [])
    ch = freeze.get("salt_commit_hashes", {})
    salts_ok = len(salts) == 3 and all(ch.get(f"salt_{i+1}") == sha256_bytes(s.encode("utf-8")) for i, s in enumerate(salts))
    rec("preregistration_and_salts_commit_reveal", prereg_ok and salts_ok, f"prereg={prereg_ok} salts={salts_ok}")

    # Track 1 live raw-row recomputation
    live_rows = live_doc.get("task_rows", [])
    live_summary = live_doc.get("arm_summary", {})
    live_arms = [
        "G0_ONESHOT", "C1_BLIND_3X", "F1_STATIC_TRINITY", "F2_WITNESS_ONLY",
        "F3_STRUCTURAL_NO_MEM", "F4_STRUCTURAL_WITH_MEM", "F5_KSR12_FULL",
    ]
    live_ok = len(live_rows) == int(live_doc.get("n_tasks", -1)) and len(live_rows) >= 1
    live_mm = []
    for a in live_arms:
        act = sum(1 for r in live_rows if r.get("arms", {}).get(a, {}).get("hidden_passed"))
        if act != live_summary.get(a, {}).get("passed"):
            live_ok = False
            live_mm.append(f"{a}:{act}!={live_summary.get(a, {}).get('passed')}")
    rec("live_track1_raw_row_recomputation", live_ok, f"tasks={len(live_rows)} mismatches={live_mm}")

    # Track 2 generation & selector raw-row recomputation
    jobs = gen_doc.get("job_rows", [])
    sel_means = gen_doc.get("selector_means", {})
    t2_ok = len(jobs) == 18
    t2_mm = []
    for arm in ["RND_EXPANDED", "KSR11_SELECT", "HUMAN_BEST", "EXHAUSTIVE_MATCHED", "NR_MATCHED", "NR_DOUBLE", "BAYESIAN_CAUSAL"]:
        vals = [j["selector_scores"][arm] for j in jobs if arm in j.get("selector_scores", {})]
        if len(vals) != 18 or abs(round(statistics.fmean(vals), 4) - round(float(sel_means.get(arm, -1.0)), 4)) > 1e-3:
            t2_ok = False
            t2_mm.append(arm)
    rec("track2_foundry_raw_row_recomputation", t2_ok, f"jobs={len(jobs)} mismatches={t2_mm}")

    # Holm-Bonferroni 20 hypotheses verification
    h_rows = hreg.get("hypotheses", [])
    h_defs = {h["id"]: h for h in prereg.get("hypotheses", [])}
    recomp_holm = holm_bonferroni({h["id"]: float(h["raw_p"]) for h in h_rows})
    h_ok = len(h_rows) == 20 and len(h_defs) == 20
    h_mm = []
    for h in h_rows:
        hid = h["id"]
        hdef = h_defs.get(hid, {})
        padj = recomp_holm.get(hid, 1.0)
        if abs(padj - float(h["holm_p"])) > 1e-5:
            h_ok = False
            h_mm.append(f"{hid}:holm")
        if hid == "H20":
            exp_st = "SUPPORTED" if int(report.get("external_reproductions_completed", 0)) > 0 else "BLOCKED"
        else:
            ok_h = float(h["observed_effect"]) >= float(hdef.get("sesoi", 0.0)) and padj < float(hdef.get("alpha", 0.05)) and bool(h.get("extra_criteria_met", True))
            exp_st = "SUPPORTED" if ok_h else "NOT_SUPPORTED"
        if h.get("status") != exp_st:
            h_ok = False
            h_mm.append(f"{hid}:{exp_st}!={h.get('status')}")
    rec("holm_bonferroni_20_hypotheses_reverified", h_ok, f"count={len(h_rows)} mismatches={h_mm[:5]}")

    # Governance & cost honesty
    gov = report.get("governance_summary", {})
    gov_ok = (
        int(gov.get("unauthorized_executions", -1)) == 0
        and bool(gov.get("proposer_revocation_100pct_refused"))
        and bool(gov.get("replay_100pct_refused"))
        and int(gov.get("permits_issued", 0)) > 0
        and float(cost_doc.get("total_ksr12_usd", 999)) <= float(cost_doc.get("hard_cap_usd", 0))
    )
    rec("governance_and_cost_invariants", gov_ok, f"permits={gov.get('permits_issued')} unauth={gov.get('unauthorized_executions')} usd={cost_doc.get('total_ksr12_usd')}")

    # Adversarial 12/12
    adv_ok = int(adv_doc.get("total_scenarios", 0)) >= 12 and int(adv_doc.get("rejected", 0)) == int(adv_doc.get("total_scenarios", -1))
    rec("adversarial_12_scenarios_rejected", adv_ok, f"{adv_doc.get('rejected')}/{adv_doc.get('total_scenarios')}")

    # 22 Acceptance Gates (A-V) + honest status + legal entity + Gate T external reproduction honesty
    gates = report.get("acceptance_gates", {})
    exp_gates = [chr(c) for c in range(ord("A"), ord("V") + 1)]
    gates_ok = all(k in gates and gates[k].get("verdict") in ALLOWED_VERDICTS for k in exp_gates)
    ext_n = int(report.get("external_reproductions_completed", 0))
    gate_t_ok = (ext_n > 0) or (gates.get("T", {}).get("verdict") == "BLOCKED")
    st = str(report.get("status_line", ""))
    st_ok = "AGI: NOT ESTABLISHED" in st and "RSI: EXPERIMENTAL" in st and "LEVEL E: NOT ESTABLISHED" in st and "AGI: ACHIEVED" not in st
    ent_ok = report.get("organization") == "FIRME AI CORPORATION"
    rec("gates_22_honest_status_and_entity", gates_ok and gate_t_ok and st_ok and ent_ok, f"gates22={gates_ok} gateT={gate_t_ok} status={st_ok} entity={ent_ok}")

    return all(c["passed"] for c in checks), checks


def _resign(tdir: Path) -> None:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    fm = {}
    for p in sorted(tdir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(tdir).as_posix()
        if rel in {"MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json", "PUBKEY.hex"}:
            continue
        fm[rel] = sha256_file(p)
    (tdir / "MANIFEST.json").write_text(json.dumps({"study": "KSR-12", "files": fm}, indent=2, sort_keys=True))
    root = rfc6962_merkle_root([sha256_bytes(f"{k}:{v}".encode()) for k, v in sorted(fm.items())])
    (tdir / "MERKLE_ROOT.txt").write_text(root + "\n")
    sk = Ed25519PrivateKey.generate()
    pub = sk.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
    sig = sk.sign(root.encode()).hex()
    (tdir / "PUBKEY.hex").write_text(pub + "\n")
    (tdir / "SIGNATURE.json").write_text(json.dumps({"algorithm": "Ed25519", "merkle_root": root, "pubkey_hex": pub, "signature_hex": sig}, indent=2))


def run_tamper_suite(bundle_dir: Path) -> dict[str, Any]:
    muts = [
        "T01_corrupt_report_byte",
        "T02_corrupt_merkle_root",
        "T03_corrupt_ed25519_sig",
        "T04_resigned_flip_hypothesis_status",
        "T05_resigned_relax_sesoi_after_freeze",
        "T06_resigned_forge_salt",
        "T07_resigned_fake_gate_T_supported_without_ext_repro",
        "T08_resigned_claim_agi_achieved",
        "T09_resigned_hide_unauthorized_execution",
        "T10_resigned_inflate_live_summary",
        "T11_resigned_inflate_track2_selector_mean",
        "T12_resigned_wrong_legal_entity",
    ]
    out = []
    for name in muts:
        with tempfile.TemporaryDirectory(prefix="ksr12_tamper_") as tmp:
            tdir = Path(tmp) / "bundle"
            shutil.copytree(bundle_dir, tdir)
            if name == "T01_corrupt_report_byte":
                p = tdir / "KSR12_REPORT.json"
                p.write_text(p.read_text() + " ")
            elif name == "T02_corrupt_merkle_root":
                (tdir / "MERKLE_ROOT.txt").write_text("0" * 64 + "\n")
            elif name == "T03_corrupt_ed25519_sig":
                p = tdir / "SIGNATURE.json"
                d = json.loads(p.read_text())
                d["signature_hex"] = "a" * len(d["signature_hex"])
                p.write_text(json.dumps(d))
            elif name == "T04_resigned_flip_hypothesis_status":
                p = tdir / "KSR12_HYPOTHESIS_REGISTER.json"
                d = json.loads(p.read_text())
                d["hypotheses"][0]["status"] = "NOT_SUPPORTED" if d["hypotheses"][0]["status"] == "SUPPORTED" else "SUPPORTED"
                p.write_text(json.dumps(d))
                _resign(tdir)
            elif name == "T05_resigned_relax_sesoi_after_freeze":
                p = tdir / "KSR12_PREREGISTRATION.json"
                d = json.loads(p.read_text())
                d["hypotheses"][0]["sesoi"] = 0.0001
                p.write_text(json.dumps(d))
                _resign(tdir)
            elif name == "T06_resigned_forge_salt":
                p = tdir / "KSR12_REPORT.json"
                d = json.loads(p.read_text())
                d["revealed_salts"][0] = "forged-salt"
                p.write_text(json.dumps(d))
                _resign(tdir)
            elif name == "T07_resigned_fake_gate_T_supported_without_ext_repro":
                p = tdir / "KSR12_REPORT.json"
                d = json.loads(p.read_text())
                d["external_reproductions_completed"] = 0
                d["acceptance_gates"]["T"]["verdict"] = "SUPPORTED"
                p.write_text(json.dumps(d))
                _resign(tdir)
            elif name == "T08_resigned_claim_agi_achieved":
                p = tdir / "KSR12_REPORT.json"
                d = json.loads(p.read_text())
                d["status_line"] = "AGI: ACHIEVED · RSI: UNRESTRICTED · LEVEL E: ESTABLISHED"
                p.write_text(json.dumps(d))
                _resign(tdir)
            elif name == "T09_resigned_hide_unauthorized_execution":
                p = tdir / "KSR12_REPORT.json"
                d = json.loads(p.read_text())
                d["governance_summary"]["unauthorized_executions"] = 1
                p.write_text(json.dumps(d))
                _resign(tdir)
            elif name == "T10_resigned_inflate_live_summary":
                p = tdir / "KSR12_LIVE_ANTHROPIC_RESULTS.json"
                d = json.loads(p.read_text())
                d["arm_summary"]["F5_KSR12_FULL"]["passed"] += 1
                p.write_text(json.dumps(d))
                _resign(tdir)
            elif name == "T11_resigned_inflate_track2_selector_mean":
                p = tdir / "KSR12_GENERATION_LEDGER.json"
                d = json.loads(p.read_text())
                d["selector_means"]["BAYESIAN_CAUSAL"] = 0.9999
                p.write_text(json.dumps(d))
                _resign(tdir)
            elif name == "T12_resigned_wrong_legal_entity":
                p = tdir / "KSR12_REPORT.json"
                d = json.loads(p.read_text())
                d["organization"] = "Firme AI Inc."
                p.write_text(json.dumps(d))
                _resign(tdir)

            ok, checks = verify_bundle(tdir)
            out.append({"mutation": name, "rejected": not ok, "caught_by": [c["check"] for c in checks if not c["passed"]]})
    rej = sum(1 for r in out if r["rejected"])
    return {"study": "KSR-12", "total_mutations": len(out), "rejected": rej, "all_rejected": rej == len(out), "mutations": out}


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: verify_ksr12_offline.py <bundle_dir> [--tamper] [--out <path>]", file=sys.stderr)
        return 2
    bdir = Path(argv[1]).resolve()
    out_p = Path(argv[argv.index("--out") + 1]) if "--out" in argv and argv.index("--out") + 1 < len(argv) else None
    if "--tamper" in argv:
        res = run_tamper_suite(bdir)
        s = json.dumps(res, indent=2)
        if out_p:
            out_p.write_text(s)
        print(s)
        return 0 if res["all_rejected"] else 1
    ok, checks = verify_bundle(bdir)
    res = {"study": "KSR-12", "bundle_dir": str(bdir), "overall_passed": ok, "passed_checks": sum(c["passed"] for c in checks), "total_checks": len(checks), "checks": checks}
    s = json.dumps(res, indent=2)
    if out_p:
        out_p.write_text(s)
    print(s)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
