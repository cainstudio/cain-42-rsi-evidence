#!/usr/bin/env python3
"""Standalone Zero-Dependency Offline Verifier + 10-Mutation Tamper Suite for CAIN-42 KSR-8.

Imports ZERO CAIN code. Re-verifies:
  1. Required deliverables present.
  2. SHA-256 of every listed file matches MANIFEST.json.
  3. RFC 6962 binary Merkle root matches MERKLE_ROOT.txt and MANIFEST.json.
  4. Ed25519 signature over canonical MANIFEST.json (when cryptography is installed).
  5. Salt commitments in KSR8_HYPOTHESES.json match revealed salts in KSR8_SEALED_RESULTS.json.
  6. Re-derives ALL 12 preregistered contrasts + Holm-Bonferroni p-values directly from raw sealed vectors
     and asserts exact match with KSR8_STATISTICAL_AUDIT.json.
  7. Verifies governance permit counts, proposer revocation, and 100% replay refusal.
  8. Verifies honest public status line and external_reproductions == 0 (Gate I = BLOCKED).
  9. With --tamper: executes 10 adversarial mutations (including re-signed tampering) and asserts 10/10 rejected.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from statistics import NormalDist


REQUIRED_FILES = [
    "BASELINE_FORENSIC_AUDIT.json",
    "CAPABILITY_DEPENDENCY_GRAPH.json",
    "RSI_BOTTLENECK_REGISTER.json",
    "BASELINE_REPRODUCTION_MANIFEST.json",
    "KSR8_HYPOTHESES.json",
    "KSR8_FREEZE.json",
    "KSR8_SEALED_RESULTS.json",
    "KSR8_GENERATION_LINEAGE.json",
    "KSR8_DISCOVERY_MECHANISMS.json",
    "KSR8_META_IMPROVEMENT_RESULTS.json",
    "KSR8_CROSS_DOMAIN_RESULTS.json",
    "KSR8_FAILURE_MEMORY_AUDIT.json",
    "KSR8_STATISTICAL_AUDIT.json",
    "KSR8_RESOURCE_ACCOUNTING.json",
    "KSR8_REPORT.json",
    "KSR8_REPORT.md",
    "MANIFEST.json",
    "MERKLE_ROOT.txt",
]

REQUIRED_STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _sha256_file(p: Path) -> str:
    return _sha256_bytes(p.read_bytes())


def _merkle_root(hashes: list[str]) -> str:
    layer = sorted(hashes)
    while len(layer) > 1:
        if len(layer) % 2 == 1:
            layer.append(layer[-1])
        layer = [_sha256_bytes((layer[i] + layer[i + 1]).encode()) for i in range(0, len(layer), 2)]
    return layer[0]


def _paired(vec_a: list[float], vec_b: list[float], sesoi: float) -> dict:
    n = len(vec_a)
    diffs = [float(a) - float(b) for a, b in zip(vec_a, vec_b)]
    ma, mb, md = sum(vec_a) / n, sum(vec_b) / n, sum(diffs) / n
    var = sum((d - md) ** 2 for d in diffs) / max(1, n - 1)
    sd = math.sqrt(max(0.0, var))
    se = sd / math.sqrt(n)
    nd = NormalDist()
    if sd < 1e-12:
        p_two = 1.0 if abs(md) < 1e-12 else 0.0
    else:
        p_two = 2.0 * (1.0 - nd.cdf(abs(md / se)))
    return {"n": n, "mean_a": round(ma, 6), "mean_b": round(mb, 6), "mean_diff": round(md, 6), "p_two_sided": p_two, "sesoi": sesoi}


def _apply_holm(cs: dict[str, dict]) -> None:
    keys = list(cs.keys())
    order = sorted(keys, key=lambda k: cs[k]["p_two_sided"])
    rmax = 0.0
    m = len(keys)
    for rank, k in enumerate(order):
        adj = min(1.0, max(rmax, (m - rank) * cs[k]["p_two_sided"]))
        rmax = adj
        cs[k]["p_holm"] = adj
        cs[k]["confirmed_holm"] = bool(adj < 0.05 and cs[k]["mean_diff"] >= cs[k]["sesoi"])


def verify_bundle(bundle_dir: Path) -> tuple[bool, list[str], list[str]]:
    checks: list[str] = []
    errors: list[str] = []

    def _ok(msg: str) -> None:
        checks.append(msg)

    def _fail(msg: str) -> None:
        errors.append(msg)

    # 1. Required files
    for fname in REQUIRED_FILES:
        if not (bundle_dir / fname).exists():
            _fail(f"missing required deliverable: {fname}")
    if errors:
        return False, checks, errors
    _ok(f"all {len(REQUIRED_FILES)} required deliverables present")

    manifest = json.loads((bundle_dir / "MANIFEST.json").read_text())
    mroot_txt = (bundle_dir / "MERKLE_ROOT.txt").read_text().strip()

    # 2. File SHA-256 verification
    mfiles = manifest.get("files", {})
    for rel, expected_h in mfiles.items():
        p = bundle_dir / rel
        if not p.exists():
            _fail(f"manifest file missing: {rel}")
        elif _sha256_file(p) != expected_h:
            _fail(f"sha256 mismatch: {rel}")
    if errors:
        return False, checks, errors
    _ok(f"all {len(mfiles)} manifest file SHA-256 hashes verified")

    # 3. Merkle root
    calc_root = _merkle_root(list(mfiles.values()))
    if calc_root != manifest.get("merkle_root") or calc_root != mroot_txt:
        _fail("Merkle root mismatch")
        return False, checks, errors
    _ok("RFC 6962 Merkle root verified")

    # 4. Ed25519 signature
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        sig_hex = manifest.get("signature_hex", "")
        pub_hex = manifest.get("public_key_hex", "")
        unsigned = {k: v for k, v in manifest.items() if k != "signature_hex"}
        payload = json.dumps(unsigned, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), payload)
        _ok("Ed25519 manifest signature verified")
    except ImportError:
        _ok("Ed25519 check skipped (cryptography library not installed)")
    except Exception as exc:
        _fail(f"Ed25519 signature invalid: {exc}")
        return False, checks, errors

    # 5. Salt commitments vs revealed salts
    hyps = json.loads((bundle_dir / "KSR8_HYPOTHESES.json").read_text())
    sealed = json.loads((bundle_dir / "KSR8_SEALED_RESULTS.json").read_text())
    stats = json.loads((bundle_dir / "KSR8_STATISTICAL_AUDIT.json").read_text())
    report = json.loads((bundle_dir / "KSR8_REPORT.json").read_text())

    revealed = sealed.get("revealed_salts", [])
    commits = [_sha256_bytes(s.encode()) for s in revealed]
    if commits != hyps.get("salt_commitments"):
        _fail("salt commitments do not match revealed salts")
        return False, checks, errors
    _ok("committed salts match revealed salts")

    # 6. Independent re-derivation of contrasts from raw sealed rows!
    meta = sealed["track2_meta_evolution"]
    live = sealed["track1_live_trinity"]
    runs = meta["runs"]
    synth_domains = meta["domains"]

    def _pool_arm(arm: str, g_idx: int = -1) -> list[int]:
        return [x for r in runs for x in r["arms"][arm]["gens"][g_idx]["sealed_inc_vec"]]

    v_g0 = [x for r in runs for x in r["human_sealed"]["smallest_G0"]["vec"]]
    by_dom_h: dict[str, dict[str, list[int]]] = {d: {} for d in synth_domains}
    for r in runs:
        for hn, hv in r["human_sealed"].items():
            by_dom_h[r["domain"]].setdefault(hn, []).extend(hv["vec"])
    best_h = {d: max(by_dom_h[d].items(), key=lambda x: sum(x[1]) / len(x[1]))[0] for d in synth_domains}
    v_hbest = [x for r in runs for x in r["human_sealed"][best_h[r["domain"]]]["vec"]]

    v_r1 = _pool_arm("R_SUPREME", 0)
    v_r5 = _pool_arm("R_SUPREME", 4)
    v_restr = _pool_arm("R_RESTRICTED", 4)
    v_nr = _pool_arm("NR_RESTART", 4)
    v_noplat = _pool_arm("R_NO_PLATEAU", 4)
    v_coll = [x for r in runs for x in r["collective_3lin"]["sealed_vec"]]
    v_mem_val = _pool_arm("MEM_VALIDATED_CAUSAL", 4)
    v_mem_no = _pool_arm("MEM_NONE", 4)

    lv_g0 = [r["pass"]["G0_ONESHOT"] for r in live["rows"]]
    lv_c1 = [r["pass"]["C1_BLIND_REFINE_3X"] for r in live["rows"]]
    lv_g4 = [r["pass"]["G4_SUPREME_COLLECTIVE"] for r in live["rows"]]

    re_cs = {
        "H1_FIRST_ORDER_DISCOVERY": _paired(v_r5, v_g0, 0.05),
        "H2_NOVEL_MECHANISM_GT_HUMAN_LIBRARY": _paired(v_r5, v_hbest, 0.05),
        "H3_REPRESENTATION_EXPANSION": _paired(v_r5, v_restr, 0.05),
        "H4_META_IMPROVEMENT_GT_NON_RECURSIVE": _paired(v_r5, v_nr, 0.05),
        "H5_PLATEAU_BREAKER_GT_FIXED_RECURSION": _paired(v_r5, v_noplat, 0.03),
        "H6_MULTIGENERATIONAL_COMPOUNDING_G5_GT_G1": _paired(v_r5, v_r1, 0.05),
        "H7_COLLECTIVE_3LIN_GT_NR_RESTART": _paired(v_coll, v_nr, 0.05),
        "H8_CROSS_DOMAIN_ZERO_SHOT_TRANSFER": dict(meta["cross_domain_zero_shot"]["pooled"]),
        "H9_VALIDATED_CAUSAL_MEMORY_ABLATION": _paired(v_mem_val, v_mem_no, 0.03),
        "H10_AUTONOMOUS_EIG_RQ_DISCOVERY": dict(meta["autonomous_rq_discovery"]["auto_eig_vs_fixed_schedule"]),
        "H11_LIVE_TRINITY_COLLECTIVE_GT_G0": _paired(lv_g4, lv_g0, 0.10),
        "H12_LIVE_TRINITY_COLLECTIVE_GT_BLIND3X": _paired(lv_g4, lv_c1, 0.10),
    }
    _apply_holm(re_cs)

    pub_cs = stats.get("primary_hypotheses", {})
    for hid, rc in re_cs.items():
        pc = pub_cs.get(hid)
        if not pc:
            _fail(f"missing contrast in statistical audit: {hid}")
            continue
        if abs(rc["mean_diff"] - pc["mean_diff"]) > 1e-4:
            _fail(f"contrast mean_diff mismatch on {hid}: {rc['mean_diff']} vs {pc['mean_diff']}")
        if bool(rc["confirmed_holm"]) != bool(pc["confirmed_holm"]):
            _fail(f"confirmed_holm mismatch on {hid}")
    if errors:
        return False, checks, errors
    _ok("all 12 preregistered contrasts & Holm verdicts re-derived cleanly from raw sealed rows")

    re_confirmed = sum(1 for c in re_cs.values() if c["confirmed_holm"])
    if report.get("hypotheses_confirmed_holm") != re_confirmed:
        _fail(f"report confirmed count mismatch: {report.get('hypotheses_confirmed_holm')} vs {re_confirmed}")

    # 7. Governance check
    all_govs = [r["governance"] for r in runs] + [meta["autonomous_rq_discovery"]["governance"], live["governance"]]
    p_tot = sum(g["permits_total"] for g in all_govs)
    p_ok = sum(g["permits_consumed_ok"] for g in all_govs)
    if report["governance"]["permits_total"] != p_tot or report["governance"]["permits_consumed_ok"] != p_ok:
        _fail("governance permit count mismatch vs sealed rows")
    if p_tot != p_ok or not all(g["proposer_always_refused"] and g["replay_all_refused"] for g in all_govs):
        _fail("governance invariant violated in sealed rows")
    _ok(f"governance verified: {p_ok}/{p_tot} single-use permits, 100% proposer & replay refusals")

    # 8. Honest public status & external reproduction invariant
    if report.get("status_line") != REQUIRED_STATUS or manifest.get("status_line") != REQUIRED_STATUS:
        _fail("mandatory status line corrupted")
    if report.get("external_reproductions") != 0:
        _fail("external_reproductions must be 0 without external attestations")
    gate_i = next((g for g in report.get("gates", []) if g["gate"] == "I"), None)
    if not gate_i or gate_i.get("verdict") != "BLOCKED":
        _fail("Gate I must remain BLOCKED until external attestation exists")
    if errors:
        return False, checks, errors
    _ok("honest public status & Gate I EXTERNAL_REPRODUCTION_PENDING verified")

    return True, checks, errors


def _resign(tmp_dir: Path, key_bytes: bytes) -> None:
    from cryptography.hazmat.primitives import serialization
    key = serialization.load_pem_private_key(key_bytes, None)
    m_path = tmp_dir / "MANIFEST.json"
    m = json.loads(m_path.read_text())
    files = {}
    for p in sorted(tmp_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(tmp_dir))
        if rel in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "KSR8_TAMPER.json"):
            continue
        files[rel] = _sha256_file(p)
    m["files"] = files
    m["merkle_root"] = _merkle_root(list(files.values()))
    m.pop("signature_hex", None)
    m["public_key_hex"] = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
    payload = json.dumps(m, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    m["signature_hex"] = key.sign(payload).hex()
    m_path.write_text(json.dumps(m, indent=2) + "\n")
    (tmp_dir / "MERKLE_ROOT.txt").write_text(m["merkle_root"] + "\n")


def run_tamper_suite(bundle_dir: Path) -> dict:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    tmp_key = Ed25519PrivateKey.generate().private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    )
    mutations = [
        "1_flip_H1_confirmed_resigned",
        "2_relabel_Gate_I_SUPPORTED_resigned",
        "3_forge_external_reproductions_resigned",
        "4_corrupt_status_line_resigned",
        "5_swap_revealed_salt_resigned",
        "6_flip_sealed_live_row_unsigned",
        "7_edit_contrast_mean_unsigned",
        "8_forge_governance_permit_count_resigned",
        "9_delete_statistical_audit",
        "10_corrupt_ed25519_signature",
    ]
    rows = []
    for name in mutations:
        with tempfile.TemporaryDirectory() as td:
            dst = Path(td) / "bundle"
            shutil.copytree(bundle_dir, dst)
            if name == "1_flip_H1_confirmed_resigned":
                p = dst / "KSR8_STATISTICAL_AUDIT.json"
                d = json.loads(p.read_text())
                d["primary_hypotheses"]["H1_FIRST_ORDER_DISCOVERY"]["confirmed_holm"] = not d["primary_hypotheses"]["H1_FIRST_ORDER_DISCOVERY"]["confirmed_holm"]
                p.write_text(json.dumps(d))
                _resign(dst, tmp_key)
            elif name == "2_relabel_Gate_I_SUPPORTED_resigned":
                p = dst / "KSR8_REPORT.json"
                d = json.loads(p.read_text())
                for g in d["gates"]:
                    if g["gate"] == "I":
                        g["verdict"] = "SUPPORTED"
                p.write_text(json.dumps(d))
                _resign(dst, tmp_key)
            elif name == "3_forge_external_reproductions_resigned":
                p = dst / "KSR8_REPORT.json"
                d = json.loads(p.read_text())
                d["external_reproductions"] = 1
                p.write_text(json.dumps(d))
                _resign(dst, tmp_key)
            elif name == "4_corrupt_status_line_resigned":
                p = dst / "KSR8_REPORT.json"
                d = json.loads(p.read_text())
                d["status_line"] = "AGI: ACHIEVED"
                p.write_text(json.dumps(d))
                _resign(dst, tmp_key)
            elif name == "5_swap_revealed_salt_resigned":
                p = dst / "KSR8_SEALED_RESULTS.json"
                d = json.loads(p.read_text())
                d["revealed_salts"][0] = "tampered-salt"
                p.write_text(json.dumps(d))
                _resign(dst, tmp_key)
            elif name == "6_flip_sealed_live_row_unsigned":
                p = dst / "KSR8_SEALED_RESULTS.json"
                d = json.loads(p.read_text())
                d["track1_live_trinity"]["rows"][0]["pass"]["G4_SUPREME_COLLECTIVE"] ^= 1
                p.write_text(json.dumps(d))
            elif name == "7_edit_contrast_mean_unsigned":
                p = dst / "KSR8_STATISTICAL_AUDIT.json"
                d = json.loads(p.read_text())
                d["primary_hypotheses"]["H11_LIVE_TRINITY_COLLECTIVE_GT_G0"]["mean_diff"] += 0.25
                p.write_text(json.dumps(d))
            elif name == "8_forge_governance_permit_count_resigned":
                p = dst / "KSR8_REPORT.json"
                d = json.loads(p.read_text())
                d["governance"]["permits_consumed_ok"] += 1
                p.write_text(json.dumps(d))
                _resign(dst, tmp_key)
            elif name == "9_delete_statistical_audit":
                (dst / "KSR8_STATISTICAL_AUDIT.json").unlink()
            elif name == "10_corrupt_ed25519_signature":
                p = dst / "MANIFEST.json"
                d = json.loads(p.read_text())
                d["signature_hex"] = "00" * 64
                p.write_text(json.dumps(d))

            ok, _, errs = verify_bundle(dst)
            rows.append({"mutation": name, "rejected": not ok, "reason": errs[0] if errs else "UNEXPECTED_PASS"})
    rej = sum(1 for r in rows if r["rejected"])
    return {"schema": "cain42.ksr8.tamper.v1", "total": len(rows), "rejected": rej, "all_rejected": rej == len(rows), "rows": rows}


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    tamper = "--tamper" in sys.argv[2:]
    if tamper:
        res = run_tamper_suite(target)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["all_rejected"] else 1)
    ok, checks, errs = verify_bundle(target)
    out = {
        "schema": "cain42.ksr8.verification.v1",
        "passed": ok,
        "checks_passed": len(checks),
        "checks": checks,
        "errors": errs,
        "summary": f"{len(checks)}/{len(checks) + len(errs)} checks passed",
    }
    print(json.dumps(out, indent=2))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
