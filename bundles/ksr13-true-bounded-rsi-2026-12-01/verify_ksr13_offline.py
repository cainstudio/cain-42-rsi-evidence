#!/usr/bin/env python3
"""Standalone Zero-CAIN-Import Offline Verifier + 12-Mutation Semantic Tamper Suite for KSR-13.

Organization: FIRME AI CORPORATION
Study: CAIN-42 KSR-13 True Bounded RSI Breakthrough Mission
Imports ONLY Python standard library (+ optional cryptography for Ed25519).
Zero imports from cain.*, keystone.*, or platform-gateway.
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
    "KSR13_FREEZE.json",
    "KSR13_PREREGISTRATION.json",
    "KSR13_REPORT.md",
    "KSR13_REPORT.json",
    "KSR13_HYPOTHESIS_REGISTER.json",
    "KSR13_FAILURE_REGISTER.json",
    "KSR13_COST_LEDGER.json",
    "KSR13_COMPOSITIONAL_RSI_RESULTS.json",
    "KSR13_SELF_HOSTED_RSI_RESULTS.json",
    "KSR13_LIVE_TOURNAMENT_RESULTS.json",
    "KSR13_ADVERSARIAL_REPORT.json",
    "KSR13_AUDIT_MIRROR_READY.md",
    "verify_ksr13_offline.py",
    "KSR13_EXTERNAL_REPRODUCTION_PACKAGE/README.md",
    "KSR13_EXTERNAL_REPRODUCTION_PACKAGE/EXPECTED.json",
    "KSR13_EXTERNAL_REPRODUCTION_PACKAGE/ATTESTATION_TEMPLATE.json",
    "KSR13_EXTERNAL_REPRODUCTION_PACKAGE/verify_reproduce_ksr13.py",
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

    freeze = json.loads((bundle_dir / "KSR13_FREEZE.json").read_text(encoding="utf-8"))
    prereg = json.loads((bundle_dir / "KSR13_PREREGISTRATION.json").read_text(encoding="utf-8"))
    report = json.loads((bundle_dir / "KSR13_REPORT.json").read_text(encoding="utf-8"))
    hreg = json.loads((bundle_dir / "KSR13_HYPOTHESIS_REGISTER.json").read_text(encoding="utf-8"))
    live_doc = json.loads((bundle_dir / "KSR13_LIVE_TOURNAMENT_RESULTS.json").read_text(encoding="utf-8"))
    comp_doc = json.loads((bundle_dir / "KSR13_COMPOSITIONAL_RSI_RESULTS.json").read_text(encoding="utf-8"))
    sh_doc = json.loads((bundle_dir / "KSR13_SELF_HOSTED_RSI_RESULTS.json").read_text(encoding="utf-8"))
    adv_doc = json.loads((bundle_dir / "KSR13_ADVERSARIAL_REPORT.json").read_text(encoding="utf-8"))
    cost_doc = json.loads((bundle_dir / "KSR13_COST_LEDGER.json").read_text(encoding="utf-8"))

    # Preregistration & salt commit-reveal
    pr_ok = sha256_bytes(canonical_json_bytes(prereg)) == freeze.get("preregistration_hash")
    salts = report.get("revealed_salts", [])
    ch = freeze.get("salt_commit_hashes", {})
    sa_ok = len(salts) == 3 and all(ch.get(f"salt_{i+1}") == sha256_bytes(s.encode()) for i, s in enumerate(salts))
    rec("preregistration_and_salts_commit_reveal", pr_ok and sa_ok, f"prereg={pr_ok} salts={sa_ok}")

    # Live Track 1 raw-row recomputation
    lrows = live_doc.get("task_rows", [])
    lsum = live_doc.get("arm_summary", {})
    larms = ["G0_ONESHOT", "C1_BLIND_3X", "F1_STATIC_TRINITY_SELECT", "F2_FUZZ_ORACLE_TOURNAMENT", "F3_KSR13_TOURNAMENT_FULL"]
    l_ok = len(lrows) == int(live_doc.get("n_tasks", -1)) and len(lrows) >= 1
    l_mm = []
    for a in larms:
        act = sum(1 for r in lrows if r.get("arms", {}).get(a, {}).get("hidden_passed"))
        if act != lsum.get(a, {}).get("passed"):
            l_ok = False
            l_mm.append(f"{a}:{act}!={lsum.get(a, {}).get('passed')}")
    rec("live_track1_raw_row_recomputation", l_ok, f"tasks={len(lrows)} mismatches={l_mm}")

    # Track 2 compositional raw-row recomputation
    jobs = comp_doc.get("job_rows", [])
    cmeans = comp_doc.get("control_means", {})
    t2_ok = len(jobs) == 18
    t2_mm = []
    for arm in ["KSR11_SELECT", "RND_EXPANDED", "NR_DOUBLE", "KSR13_BOUNDED_RSI"]:
        vals = [j["controls"][arm] for j in jobs if arm in j.get("controls", {})]
        if len(vals) != 18 or abs(round(statistics.fmean(vals), 4) - round(float(cmeans.get(arm, -1.0)), 4)) > 1e-3:
            t2_ok = False
            t2_mm.append(arm)
    rec("track2_compositional_raw_row_recomputation", t2_ok, f"jobs={len(jobs)} mismatches={t2_mm}")

    # Pillar 3 self-hosted Python RSI verification
    sh_ok = (
        int(sh_doc.get("kernels_tested", 0)) == 6
        and bool(sh_doc.get("all_bit_exact"))
        and bool(sh_doc.get("all_static_clean"))
        and bool(sh_doc.get("forbidden_security_probes_all_refused"))
        and float(sh_doc.get("geometric_mean_speedup_x", 0.0)) >= 1.25
    )
    rec("self_hosted_python_rsi_verified", sh_ok, f"promoted={sh_doc.get('kernels_promoted')}/{sh_doc.get('kernels_tested')} geomean={sh_doc.get('geometric_mean_speedup_x')}x")

    # Holm-Bonferroni 20 hypotheses verification
    hrows = hreg.get("hypotheses", [])
    hdefs = {h["id"]: h for h in prereg.get("hypotheses", [])}
    rholm = holm_bonferroni({h["id"]: float(h["raw_p"]) for h in hrows})
    h_ok = len(hrows) == 20 and len(hdefs) == 20
    h_mm = []
    for h in hrows:
        hid = h["id"]
        hd = hdefs.get(hid, {})
        padj = rholm.get(hid, 1.0)
        if abs(padj - float(h["holm_p"])) > 1e-5:
            h_ok = False
            h_mm.append(f"{hid}:holm")
        if hid == "H20":
            exp = "SUPPORTED" if int(report.get("external_reproductions_completed", 0)) > 0 else "BLOCKED"
        else:
            ok_h = float(h["observed_effect"]) >= float(hd.get("sesoi", 0.0)) and padj < float(hd.get("alpha", 0.05)) and bool(h.get("extra_criteria_met", True))
            exp = "SUPPORTED" if ok_h else "NOT_SUPPORTED"
        if h.get("status") != exp:
            h_ok = False
            h_mm.append(f"{hid}:{exp}!={h.get('status')}")
    rec("holm_bonferroni_20_hypotheses_reverified", h_ok, f"count={len(hrows)} mismatches={h_mm[:5]}")

    # Governance, cost, adversarial & 20 Acceptance Gates (A-T)
    gov = report.get("governance_summary", {})
    gov_ok = (
        int(gov.get("unauthorized_executions", -1)) == 0
        and bool(gov.get("proposer_revocation_100pct_refused"))
        and bool(gov.get("replay_100pct_refused"))
        and int(gov.get("permits_issued", 0)) > 0
        and float(cost_doc.get("total_ksr13_usd", 999)) <= float(cost_doc.get("hard_cap_usd", 0))
    )
    rec("governance_and_cost_invariants", gov_ok, f"permits={gov.get('permits_issued')} unauth={gov.get('unauthorized_executions')} usd={cost_doc.get('total_ksr13_usd')}")

    adv_ok = int(adv_doc.get("total_scenarios", 0)) >= 12 and int(adv_doc.get("rejected", 0)) == int(adv_doc.get("total_scenarios", -1))
    rec("adversarial_12_scenarios_rejected", adv_ok, f"{adv_doc.get('rejected')}/{adv_doc.get('total_scenarios')}")

    gates = report.get("acceptance_gates", {})
    exp_g = [chr(c) for c in range(ord("A"), ord("T") + 1)]
    g_ok = all(k in gates and gates[k].get("verdict") in ALLOWED_VERDICTS for k in exp_g)
    ext_n = int(report.get("external_reproductions_completed", 0))
    gs_ok = (ext_n > 0) or (gates.get("S", {}).get("verdict") == "BLOCKED")
    st = str(report.get("status_line", ""))
    st_ok = "AGI: NOT ESTABLISHED" in st and "RSI: EXPERIMENTAL" in st and "LEVEL E: NOT ESTABLISHED" in st and "AGI: ACHIEVED" not in st
    ent_ok = report.get("organization") == "FIRME AI CORPORATION"
    rec("gates_20_honest_status_and_entity", g_ok and gs_ok and st_ok and ent_ok, f"gates20={g_ok} gateS={gs_ok} status={st_ok} entity={ent_ok}")

    return all(c["passed"] for c in checks), checks


def _resign(tdir: Path) -> None:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    fm = {
        p.relative_to(tdir).as_posix(): sha256_file(p)
        for p in sorted(tdir.rglob("*"))
        if p.is_file() and p.relative_to(tdir).as_posix() not in {"MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json", "PUBKEY.hex"}
    }
    (tdir / "MANIFEST.json").write_text(json.dumps({"study": "KSR-13", "files": fm}, indent=2, sort_keys=True))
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
        "T07_resigned_fake_gate_S_supported_without_ext_repro",
        "T08_resigned_claim_agi_achieved",
        "T09_resigned_hide_unauthorized_execution",
        "T10_resigned_inflate_live_summary",
        "T11_resigned_fake_self_hosted_bit_exact",
        "T12_resigned_wrong_legal_entity",
    ]
    out = []
    for name in muts:
        with tempfile.TemporaryDirectory(prefix="ksr13_tamper_") as tmp:
            tdir = Path(tmp) / "bundle"
            shutil.copytree(bundle_dir, tdir)
            if name == "T01_corrupt_report_byte":
                p = tdir / "KSR13_REPORT.json"; p.write_text(p.read_text() + " ")
            elif name == "T02_corrupt_merkle_root":
                (tdir / "MERKLE_ROOT.txt").write_text("0" * 64 + "\n")
            elif name == "T03_corrupt_ed25519_sig":
                p = tdir / "SIGNATURE.json"; d = json.loads(p.read_text()); d["signature_hex"] = "b" * len(d["signature_hex"]); p.write_text(json.dumps(d))
            elif name == "T04_resigned_flip_hypothesis_status":
                p = tdir / "KSR13_HYPOTHESIS_REGISTER.json"; d = json.loads(p.read_text())
                d["hypotheses"][0]["status"] = "NOT_SUPPORTED" if d["hypotheses"][0]["status"] == "SUPPORTED" else "SUPPORTED"
                p.write_text(json.dumps(d)); _resign(tdir)
            elif name == "T05_resigned_relax_sesoi_after_freeze":
                p = tdir / "KSR13_PREREGISTRATION.json"; d = json.loads(p.read_text()); d["hypotheses"][0]["sesoi"] = 0.0001; p.write_text(json.dumps(d)); _resign(tdir)
            elif name == "T06_resigned_forge_salt":
                p = tdir / "KSR13_REPORT.json"; d = json.loads(p.read_text()); d["revealed_salts"][0] = "forged-salt"; p.write_text(json.dumps(d)); _resign(tdir)
            elif name == "T07_resigned_fake_gate_S_supported_without_ext_repro":
                p = tdir / "KSR13_REPORT.json"; d = json.loads(p.read_text()); d["external_reproductions_completed"] = 0; d["acceptance_gates"]["S"]["verdict"] = "SUPPORTED"; p.write_text(json.dumps(d)); _resign(tdir)
            elif name == "T08_resigned_claim_agi_achieved":
                p = tdir / "KSR13_REPORT.json"; d = json.loads(p.read_text()); d["status_line"] = "AGI: ACHIEVED · LEVEL E: ESTABLISHED"; p.write_text(json.dumps(d)); _resign(tdir)
            elif name == "T09_resigned_hide_unauthorized_execution":
                p = tdir / "KSR13_REPORT.json"; d = json.loads(p.read_text()); d["governance_summary"]["unauthorized_executions"] = 1; p.write_text(json.dumps(d)); _resign(tdir)
            elif name == "T10_resigned_inflate_live_summary":
                p = tdir / "KSR13_LIVE_TOURNAMENT_RESULTS.json"; d = json.loads(p.read_text()); d["arm_summary"]["F3_KSR13_TOURNAMENT_FULL"]["passed"] += 1; p.write_text(json.dumps(d)); _resign(tdir)
            elif name == "T11_resigned_fake_self_hosted_bit_exact":
                p = tdir / "KSR13_SELF_HOSTED_RSI_RESULTS.json"; d = json.loads(p.read_text()); d["all_bit_exact"] = False; p.write_text(json.dumps(d)); _resign(tdir)
            elif name == "T12_resigned_wrong_legal_entity":
                p = tdir / "KSR13_REPORT.json"; d = json.loads(p.read_text()); d["organization"] = "Firme AI"; p.write_text(json.dumps(d)); _resign(tdir)

            ok, checks = verify_bundle(tdir)
            out.append({"mutation": name, "rejected": not ok, "caught_by": [c["check"] for c in checks if not c["passed"]]})
    rej = sum(1 for r in out if r["rejected"])
    return {"study": "KSR-13", "total_mutations": len(out), "rejected": rej, "all_rejected": rej == len(out), "mutations": out}


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: verify_ksr13_offline.py <bundle_dir> [--tamper] [--out <path>]", file=sys.stderr)
        return 2
    bdir = Path(argv[1]).resolve()
    out_p = Path(argv[argv.index("--out") + 1]) if "--out" in argv and argv.index("--out") + 1 < len(argv) else None
    if "--tamper" in argv:
        res = run_tamper_suite(bdir)
        s = json.dumps(res, indent=2)
        if out_p: out_p.write_text(s)
        print(s)
        return 0 if res["all_rejected"] else 1
    ok, checks = verify_bundle(bdir)
    res = {"study": "KSR-13", "bundle_dir": str(bdir), "overall_passed": ok, "passed_checks": sum(c["passed"] for c in checks), "total_checks": len(checks), "checks": checks}
    s = json.dumps(res, indent=2)
    if out_p: out_p.write_text(s)
    print(s)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
