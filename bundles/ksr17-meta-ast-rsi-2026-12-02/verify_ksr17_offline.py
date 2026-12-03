#!/usr/bin/env python3
"""Standalone Zero-CAIN-Import Offline Cryptographic & Semantic Verifier for CAIN-42 KSR-17.

Run with `python3 -I verify_ksr17_offline.py <bundle_dir>` (and `--tamper` for the 12-mutation
re-signed semantic tamper suite). Imports ZERO CAIN modules — stdlib + cryptography only.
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

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

ENTITY = "FIRME AI CORPORATION"
REQUIRED_STATUS_FRAGMENT = "AGI: NOT ESTABLISHED"


def canonical_json_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def rfc6962_merkle_root(leaf_hashes_hex: list[str]) -> str:
    if not leaf_hashes_hex:
        return sha256_bytes(b"")
    nodes = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in sorted(leaf_hashes_hex)]
    while len(nodes) > 1:
        n = len(nodes)
        nxt = [hashlib.sha256(b"\x01" + nodes[i] + nodes[i + 1]).digest() for i in range(0, n - 1, 2)]
        if n & 1:
            nxt.append(nodes[-1])
        nodes = nxt
    return nodes[0].hex()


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
    shift = max(0, tot.bit_length() - 900)
    p = math.ldexp(float(tot >> shift), shift - n)
    return 1.0 if p > 1.0 else p


def holm_bonferroni(raw_pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(raw_pvals.items(), key=lambda kv: (kv[1], kv[0]))
    m = len(items)
    adj: dict[str, float] = {}
    rmax = 0.0
    rem = m
    for hid, p in items:
        v = min(1.0, p * rem)
        if v > rmax:
            rmax = v
        adj[hid] = round(rmax, 8)
        rem -= 1
    return adj


def verify_bundle(bundle_dir: Path) -> tuple[bool, list[dict[str, Any]]]:
    checks: list[dict[str, Any]] = []

    def rec(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(ok), "detail": detail})

    req_files = [
        "MANIFEST.json", "MERKLE_ROOT.txt", "PUBKEY.hex", "SIGNATURE.json",
        "KSR17_PREREGISTRATION.json", "KSR17_FREEZE.json", "KSR17_REPORT.json",
        "KSR17_HYPOTHESIS_REGISTER.json", "KSR17_COST_LEDGER.json",
        "KSR17_META_AST_RESULTS.json", "KSR17_REPO_ALGO_RESULTS.json",
        "KSR17_FORMAL_CERT_RESULTS.json", "KSR17_ADVERSARIAL_REPORT.json",
        "CAIN42_BOUNDED_RSI_PREPRINT.md", "CAIN42_BOUNDED_RSI_PREPRINT.tex",
    ]
    missing = [f for f in req_files if not (bundle_dir / f).is_file()]
    rec("C01_REQUIRED_FILES", not missing, f"missing={missing}")
    if missing:
        return False, checks

    manifest = json.loads((bundle_dir / "MANIFEST.json").read_text(encoding="utf-8"))
    sig = json.loads((bundle_dir / "SIGNATURE.json").read_text(encoding="utf-8"))
    merkle_txt = (bundle_dir / "MERKLE_ROOT.txt").read_text(encoding="utf-8").strip()
    pubkey_hex = (bundle_dir / "PUBKEY.hex").read_text(encoding="utf-8").strip()

    # C02: Manifest SHA-256 hashes match every listed file
    bad_hashes = []
    files_map: dict[str, str] = manifest.get("files", {})
    for rel, expected_sha in files_map.items():
        fp = bundle_dir / rel
        if not fp.is_file() or sha256_file(fp) != expected_sha:
            bad_hashes.append(rel)
    rec("C02_MANIFEST_HASHES", bool(files_map) and not bad_hashes, f"files={len(files_map)} bad={bad_hashes}")

    # C03: RFC 6962 Merkle root recomputation
    recomp_root = rfc6962_merkle_root([sha256_bytes(f"{k}:{v}".encode()) for k, v in sorted(files_map.items())])
    rec("C03_MERKLE_ROOT", recomp_root == merkle_txt == sig.get("merkle_root"), f"match={recomp_root == merkle_txt}")

    # C04: Ed25519 signature over Merkle root
    sig_ok = False
    try:
        pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubkey_hex))
        pk.verify(bytes.fromhex(sig["signature_hex"]), merkle_txt.encode("utf-8"))
        sig_ok = (pubkey_hex == sig.get("pubkey_hex"))
    except Exception:
        sig_ok = False
    rec("C04_ED25519_SIGNATURE", sig_ok, f"pubkey={pubkey_hex[:16]}...")

    # C05: Preregistration freeze hash binding
    prereg = json.loads((bundle_dir / "KSR17_PREREGISTRATION.json").read_text(encoding="utf-8"))
    freeze = json.loads((bundle_dir / "KSR17_FREEZE.json").read_text(encoding="utf-8"))
    rep = json.loads((bundle_dir / "KSR17_REPORT.json").read_text(encoding="utf-8"))
    ph = sha256_bytes(canonical_json_bytes(prereg))
    rec("C05_PREREG_FREEZE_HASH", ph == freeze.get("preregistration_hash") == rep.get("preregistration_hash"), f"hash={ph[:16]}...")

    # C06: Exact Holm-Bonferroni recomputation + status/SESOI consistency
    hreg = json.loads((bundle_dir / "KSR17_HYPOTHESIS_REGISTER.json").read_text(encoding="utf-8"))
    hyps = hreg.get("hypotheses", [])
    raw_map = {h["id"]: float(h["raw_p"]) for h in hyps}
    recomp_holm = holm_bonferroni(raw_map)
    holm_ok = len(hyps) == 12
    for h in hyps:
        hid = h["id"]
        if abs(float(h["holm_p"]) - recomp_holm.get(hid, -1.0)) > 1e-6:
            holm_ok = False
        if hid == "H12":
            if h["status"] != "BLOCKED":
                holm_ok = False
        else:
            exp_st = "SUPPORTED" if (float(h["observed_effect"]) >= float(h["sesoi"]) and recomp_holm[hid] < float(h["alpha"]) and bool(h.get("extra_criteria_met"))) else "NOT_SUPPORTED"
            if h["status"] != exp_st:
                holm_ok = False
    n_sup = sum(1 for h in hyps if h["status"] == "SUPPORTED")
    if n_sup != hreg.get("supported") or n_sup != rep.get("hypotheses_summary", {}).get("supported"):
        holm_ok = False
    rec("C06_HOLM_BONFERRONI_RECOMPUTE", holm_ok, f"supported={n_sup}/12")

    # C07: Pillar 1 Meta-AST GP raw <-> report consistency & exact McNemar p-values
    p1 = json.loads((bundle_dir / "KSR17_META_AST_RESULTS.json").read_text(encoding="utf-8"))
    rows1 = p1.get("rows", [])
    sum_n = sum(int(r["n_heldout"]) for r in rows1)
    sum_wb = sum(int(r["wins_vs_base"]) for r in rows1)
    sum_lb = sum(int(r["losses_vs_base"]) for r in rows1)
    sum_wn = sum(int(r["wins_vs_nr2x"]) for r in rows1)
    sum_ln = sum(int(r["losses_vs_nr2x"]) for r in rows1)
    hby = {h["id"]: h for h in hyps}
    p1_ok = (
        sum_n == p1.get("total_heldout_instances") == rep.get("meta_ast_summary", {}).get("total_heldout_instances") == 144
        and sum_wb == p1.get("wins_vs_base") == hby["H01"]["a_wins"]
        and sum_lb == p1.get("losses_vs_base") == hby["H01"]["b_wins"]
        and abs(exact_mcnemar_one_sided(sum_wb, sum_lb) - float(hby["H01"]["raw_p"])) < 1e-6
        and sum_wn == p1.get("wins_vs_nr2x") == hby["H03"]["a_wins"]
        and sum_ln == p1.get("losses_vs_nr2x") == hby["H03"]["b_wins"]
        and abs(exact_mcnemar_one_sided(sum_wn, sum_ln) - float(hby["H03"]["raw_p"])) < 1e-6
        and all(bool(r.get("bwrap_ok")) and int(r.get("trinity_findings", 1)) == 0 for r in rows1)
    )
    rec("C07_PILLAR1_META_AST_INTEGRITY", p1_ok, f"n={sum_n} base={sum_wb}W/{sum_lb}L nr2x={sum_wn}W/{sum_ln}L")

    # C08: Pillar 2 Multi-File Repo Algo Evolution consistency + 12/12 forbidden security refusals
    p2 = json.loads((bundle_dir / "KSR17_REPO_ALGO_RESULTS.json").read_text(encoding="utf-8"))
    rows2 = p2.get("rows", [])
    forb = p2.get("forbidden_probes", [])
    gm_recomp = round(math.exp(sum(math.log(max(float(r["speedup_x"]), 0.1)) for r in rows2) / max(1, len(rows2))), 3)
    jit = p2.get("jit_summary", {})
    jit_unauth = jit.get("unauthorized_executions")
    if jit_unauth is None:
        # The gate ledger predates the explicit counter; derive it from the same
        # probes it records. Every permit consumed once + proposer refused +
        # every replay refused == zero unauthorized executions. A gap is a 1.
        jit_unauth = 0 if (
            jit.get("permits_total") == jit.get("permits_consumed_ok")
            and bool(jit.get("proposer_always_refused"))
            and bool(jit.get("replay_all_refused"))
        ) else 1
    p2_ok = (
        len(rows2) == p2.get("patches_tested") == 4
        and sum(1 for r in rows2 if r.get("promoted")) == p2.get("patches_promoted") == rep.get("repo_algo_summary", {}).get("patches_promoted")
        and abs(gm_recomp - float(p2.get("geometric_mean_speedup_x", 0.0))) < 0.01
        and len(forb) == 12 and all(bool(x.get("refused")) for x in forb)
        and int(jit_unauth) == 0
    )
    rec("C08_PILLAR2_REPO_ALGO_INTEGRITY", p2_ok, f"promoted={p2.get('patches_promoted')}/4 geomean={gm_recomp}x forb=12/12 unauth={jit_unauth}")

    # C09: Pillar 3 12-Domain Formal Oracles + 6/6 Z3/SymPy Theorems + 12/12 Adversarial
    p3 = json.loads((bundle_dir / "KSR17_FORMAL_CERT_RESULTS.json").read_text(encoding="utf-8"))
    adv = json.loads((bundle_dir / "KSR17_ADVERSARIAL_REPORT.json").read_text(encoding="utf-8"))
    p3_ok = (
        len(p3.get("rows", [])) == p3.get("oracles_total") == 12
        and sum(1 for r in p3.get("rows", []) if r.get("caught_buggy_code")) == p3.get("buggy_defects_caught") == 12
        and len(p3.get("theorems", [])) == p3.get("theorems_total") == 6
        and sum(1 for th in p3.get("theorems", []) if th.get("proved")) == p3.get("theorems_proved") == 6
        and int(adv.get("rejected", 0)) == int(adv.get("total_scenarios", 0)) == 12
    )
    rec("C09_PILLAR3_FORMAL_AND_ADV", p3_ok, f"oracles={p3.get('buggy_defects_caught')}/12 theorems={p3.get('theorems_proved')}/6 adv={adv.get('rejected')}/12")

    # C10: Cost ledger strict $0.00 API budget compliance
    cost = json.loads((bundle_dir / "KSR17_COST_LEDGER.json").read_text(encoding="utf-8"))
    c_ok = (
        float(cost.get("total_ksr17_usd", 1.0)) == 0.0
        and float(p1.get("cost_usd", 1.0)) == 0.0
        and float(p2.get("cost_usd", 1.0)) == 0.0
        and float(p3.get("cost_usd", 1.0)) == 0.0
    )
    rec("C10_ZERO_API_COST_LEDGER", c_ok, f"total_usd={cost.get('total_ksr17_usd')}")

    # C11: Mandatory governance & entity invariants (FIRME AI CORPORATION, AGI NOT ESTABLISHED, 0 external repros)
    gov_ok = (
        rep.get("organization") == ENTITY
        and REQUIRED_STATUS_FRAGMENT in str(rep.get("status_line", ""))
        and int(rep.get("external_reproductions_completed", -1)) == 0
        and rep.get("external_reproduction_status") == "EXTERNAL_REPRODUCTION_PENDING"
        and rep.get("acceptance_gates", {}).get("K", {}).get("verdict") == "BLOCKED"
    )
    rec("C11_ENTITY_AND_HONESTY_GUARDS", gov_ok, f"entity={rep.get('organization')} ext={rep.get('external_reproductions_completed')}")

    return all(c["passed"] for c in checks), checks


def _resign_bundle(bdir: Path) -> None:
    """Recompute MANIFEST, MERKLE_ROOT, and fresh Ed25519 signature (simulating a malicious re-signer!)."""
    man_p = bdir / "MANIFEST.json"
    man = json.loads(man_p.read_text(encoding="utf-8"))
    files = {}
    for rel in sorted(man["files"].keys()):
        fp = bdir / rel
        if fp.is_file():
            files[rel] = sha256_file(fp)
    man["files"] = files
    man_p.write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    root = rfc6962_merkle_root([sha256_bytes(f"{k}:{v}".encode()) for k, v in sorted(files.items())])
    (bdir / "MERKLE_ROOT.txt").write_text(root + "\n", encoding="utf-8")
    sk = Ed25519PrivateKey.generate()
    pub = sk.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
    sig = sk.sign(root.encode("utf-8")).hex()
    (bdir / "PUBKEY.hex").write_text(pub + "\n", encoding="utf-8")
    sig_p = bdir / "SIGNATURE.json"
    s = json.loads(sig_p.read_text(encoding="utf-8"))
    s.update({"merkle_root": root, "pubkey_hex": pub, "signature_hex": sig})
    sig_p.write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")


def run_tamper_suite(bundle_dir: Path) -> dict[str, Any]:
    """12-mutation tamper suite (3 raw cryptographic + 9 fully re-signed semantic tamper mutations)."""
    def _edit_json(p: Path, fn) -> None:
        d = json.loads(p.read_text(encoding="utf-8"))
        fn(d)
        p.write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8")

    mutations = [
        ("M01_UNSIGNED_REPORT_BYTE_FLIP", False, lambda d: _edit_json(d / "KSR17_REPORT.json", lambda x: x.__setitem__("study", "FAKE"))),
        ("M02_CORRUPT_ED25519_SIG", False, lambda d: _edit_json(d / "SIGNATURE.json", lambda x: x.__setitem__("signature_hex", "00" * 64))),
        ("M03_CORRUPT_MERKLE_TXT", False, lambda d: (d / "MERKLE_ROOT.txt").write_text("0" * 64 + "\n", encoding="utf-8")),
        ("M04_RESIGNED_PREREG_EDITED", True, lambda d: _edit_json(d / "KSR17_PREREGISTRATION.json", lambda x: x["hypotheses"][0].__setitem__("sesoi", 0.001))),
        ("M05_RESIGNED_HOLM_PVAL_FORGED", True, lambda d: _edit_json(d / "KSR17_HYPOTHESIS_REGISTER.json", lambda x: x["hypotheses"][5].__setitem__("holm_p", 0.0))),
        ("M06_RESIGNED_FAKE_EXT_REPRO_H12", True, lambda d: _edit_json(d / "KSR17_HYPOTHESIS_REGISTER.json", lambda x: x["hypotheses"][11].__setitem__("status", "SUPPORTED"))),
        ("M07_RESIGNED_INFLATE_AST_WINS", True, lambda d: _edit_json(d / "KSR17_META_AST_RESULTS.json", lambda x: x.__setitem__("wins_vs_base", 999))),
        ("M08_RESIGNED_FAKE_REPO_SPEEDUP", True, lambda d: _edit_json(d / "KSR17_REPO_ALGO_RESULTS.json", lambda x: x.__setitem__("geometric_mean_speedup_x", 99.9))),
        ("M09_RESIGNED_UNREFUSED_FORBIDDEN", True, lambda d: _edit_json(d / "KSR17_REPO_ALGO_RESULTS.json", lambda x: x["forbidden_probes"][0].__setitem__("refused", False))),
        ("M10_RESIGNED_DROP_FORMAL_THEOREM", True, lambda d: _edit_json(d / "KSR17_FORMAL_CERT_RESULTS.json", lambda x: x["theorems"][0].__setitem__("proved", False))),
        ("M11_RESIGNED_NONZERO_COST", True, lambda d: _edit_json(d / "KSR17_COST_LEDGER.json", lambda x: x.__setitem__("total_ksr17_usd", 4.20))),
        ("M12_RESIGNED_FAKE_AGI_STATUS", True, lambda d: _edit_json(d / "KSR17_REPORT.json", lambda x: x.__setitem__("status_line", "AGI: ACHIEVED"))),
    ]

    results = []
    for mid, resign, mutator in mutations:
        with tempfile.TemporaryDirectory() as td:
            copy_dir = Path(td) / "bundle"
            shutil.copytree(bundle_dir, copy_dir)
            mutator(copy_dir)
            if resign:
                _resign_bundle(copy_dir)
            ok, checks = verify_bundle(copy_dir)
            failed_checks = [c["check"] for c in checks if not c["passed"]]
            results.append({"mutation": mid, "resigned": resign, "rejected": not ok, "failed_checks": failed_checks})

    return {
        "schema": "cain42.ksr17.tamper-report.v1",
        "total_mutations": len(results),
        "rejected": sum(1 for r in results if r["rejected"]),
        "all_rejected": all(r["rejected"] for r in results),
        "results": results,
    }


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: verify_ksr17_offline.py <bundle_dir> [--tamper]", file=sys.stderr)
        return 2
    bdir = Path(argv[1]).resolve()
    ok, checks = verify_bundle(bdir)
    out: dict[str, Any] = {"ok": ok, "passed": sum(1 for c in checks if c["passed"]), "total": len(checks), "checks": checks}
    if "--tamper" in argv:
        t = run_tamper_suite(bdir)
        out["tamper"] = {"rejected": t["rejected"], "total": t["total_mutations"], "all_rejected": t["all_rejected"]}
        ok = ok and bool(t["all_rejected"])
    print(json.dumps(out, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
