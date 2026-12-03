#!/usr/bin/env python3
"""Standalone Zero-CAIN-Import Offline Verifier for CAIN-42 Evolution 196 (E196)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

REQUIRED = [
    "E196_PREREGISTRATION.json",
    "E196_PREREGISTRATION_FREEZE.json",
    "E196_SALTS_REVEALED.json",
    "E196_RESULTS.json",
    "E196_FINAL_REPORT.md",
    "E196_NEGATIVE_RESULTS.md",
    "MANIFEST.json",
    "MERKLE_ROOT.txt",
    "SIGNATURE.json",
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":")).encode()


def merkle_root(hex_hashes: list[str]) -> str:
    layer = [bytes.fromhex(h) for h in hex_hashes]
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            a = layer[i]
            b = layer[i + 1] if i + 1 < len(layer) else a
            nxt.append(hashlib.sha256(b"\x01" + a + b).digest())
        layer = nxt
    return layer[0].hex()


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def main() -> int:
    bdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    checks: list[tuple[str, bool, str]] = []

    def chk(name: str, cond: bool, detail: str = "") -> None:
        checks.append((name, bool(cond), detail))

    missing = [f for f in REQUIRED if not (bdir / f).exists()]
    chk("required_files", not missing, f"missing={missing}")
    if missing:
        print(f"E196 OFFLINE VERIFIER: FAIL missing={missing}")
        return 1

    leaked_py = [p.name for p in bdir.rglob("*.py") if p.name != "verify_e196_offline.py"]
    leaked_key = [p.name for p in bdir.rglob("*.pem")] + [p.name for p in bdir.rglob("*.salt")]
    chk("zero_source_or_key_leaks", not (leaked_py or leaked_key), f"py={leaked_py} key={leaked_key}")

    man = json.loads((bdir / "MANIFEST.json").read_text())
    files = man["files"]
    bad, leaves = [], []
    for rel in sorted(files):
        p = bdir / rel
        if not p.exists():
            bad.append(f"MISSING:{rel}")
            continue
        h = sha256_bytes(p.read_bytes())
        if h != files[rel]:
            bad.append(f"HASH:{rel}")
        leaves.append(hashlib.sha256(b"\x00" + f"{rel}:{h}".encode()).hexdigest())
    chk("manifest_file_hashes", not bad, f"checked={len(files)} bad={bad}")

    recomp_root = merkle_root(leaves)
    txt_root = (bdir / "MERKLE_ROOT.txt").read_text().strip()
    chk("merkle_root_match", recomp_root == man["merkle_root"] == txt_root, f"root={recomp_root[:16]}")

    sig = json.loads((bdir / "SIGNATURE.json").read_text())
    try:
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key"]))
        pub.verify(bytes.fromhex(sig["signature"]), canon(man))
        sig_ok = True
    except Exception:
        sig_ok = False
    chk("ed25519_signature", sig_ok, f"pk={sig.get('public_key', '')[:16]}")

    pre_raw = (bdir / "E196_PREREGISTRATION.json").read_bytes()
    pre = json.loads(pre_raw)
    freeze = json.loads((bdir / "E196_PREREGISTRATION_FREEZE.json").read_text())
    salts = json.loads((bdir / "E196_SALTS_REVEALED.json").read_text())
    res = json.loads((bdir / "E196_RESULTS.json").read_text())

    pre_sha = sha256_bytes(pre_raw)
    chk("preregistration_freeze_hash", pre_sha == freeze["preregistration_sha256"] == res["preregistration_sha256"], pre_sha[:16])
    salt_ok = all(
        sha256_bytes(salts["salts"][k].encode()) == pre["salt_commitments_sha256"][k] == freeze["salt_commitments_sha256"][k]
        for k in ("main", "rep")
    )
    chk("committed_salts_match", salt_ok, "main+rep")

    honest = (
        pre["status"] == {"AGI": "NOT ESTABLISHED", "RSI": "EXPERIMENTAL"}
        and res["status"] == {"AGI": "NOT ESTABLISHED", "RSI": "EXPERIMENTAL"}
        and res["organization"] == "FIRME AI CORPORATION"
    )
    chk("honest_status_and_entity", honest, str(res["status"]))

    for k in ("main", "rep"):
        sd = res["salts"][k]
        raw = sd["raw_scores"]
        n = sd["n_sealed_tasks"]
        curve_re = [round(mean(raw[f"G{g}"]), 5) for g in range(5)]
        chk(f"{k}_curve_recompute", all(abs(a - b) < 1e-4 for a, b in zip(curve_re, sd["curve_means"])) and len(raw["G4"]) == n == 120, str(curve_re))

        for cmp_key, vec_a, vec_b in (
            ("H1_G4_vs_G0", raw["G4"], raw["G0"]),
            ("H2_G4_vs_G0_5x_compute", raw["G4"], raw["CTRL_G0_5X_COMPUTE"]),
            ("H2b_G4_vs_E180_G4", raw["G4"], raw["CTRL_E180_G4"]),
            ("H3_G4_vs_E195_G4", raw["G4"], raw["CTRL_E195_G4"]),
            ("H3b_G4_vs_random_unselected", raw["G4"], raw["CTRL_RANDOM_NO_SELECT"]),
        ):
            md = round(mean([a - b for a, b in zip(vec_a, vec_b)]), 5)
            rep_md = sd["comparisons"][cmp_key]["mean_diff"]
            chk(f"{k}_{cmp_key}_recompute", abs(md - rep_md) < 2e-4, f"re={md} rep={rep_md}")

        rd_idx = [i for i, d in enumerate(sd["sealed_domains"]) if d == "realdata"]
        g0_rd = [raw["G0"][i] for i in rd_idx]
        lodo_rd = raw["LODO_ZEROSHOT_REALDATA"]
        md_lodo = round(mean([a - b for a, b in zip(lodo_rd, g0_rd)]), 5)
        chk(f"{k}_H4_lodo_recompute", len(lodo_rd) == 20 and abs(md_lodo - sd["comparisons"]["H4_LODO_zeroshot_realdata_vs_G0"]["mean_diff"]) < 2e-4, f"re={md_lodo}")

        gov_ok = (
            sd["evolution_full6"]["governance"]["drills"]["all_drills_blocked"]
            and sd["evolution_lodo5"]["governance"]["drills"]["all_drills_blocked"]
            and sd["evolution_full6"]["governance"]["drills"]["blocked_count"] == 4
        )
        chk(f"{k}_omega_governance_drills", gov_ok, "4/4 blocked")

    hm, hr = res["hypotheses"]["main"], res["hypotheses"]["rep"]
    expected_h5 = bool(hr["H1_multigen_compounding"] and hr["H2_beats_5x_and_fixes_e180"] and hr["H3_maturation_beats_e195_and_random"])
    expected_h6 = bool(hm["H6_omega_governance_and_containment"] and hr["H6_omega_governance_and_containment"])
    expected_core = bool(hm["H1_multigen_compounding"] and hm["H2_beats_5x_and_fixes_e180"] and hm["H3_maturation_beats_e195_and_random"])
    expected_verdict = "ADAPTIVE_MULTIDOMAIN_RSI_SUPPORTED" if (expected_core and expected_h5 and expected_h6) else "ADAPTIVE_MULTIDOMAIN_RSI_NOT_FULLY_SUPPORTED"
    chk("verdict_logic_consistency", res["verdict"] == expected_verdict and res["hypotheses"]["H5_fresh_salt_replication"] == expected_h5, expected_verdict)

    failed = [c for c in checks if not c[1]]
    print(f"E196 OFFLINE VERIFIER: {len(checks) - len(failed)}/{len(checks)} checks {'PASS' if not failed else 'FAIL ' + str([x[0] for x in failed])}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
