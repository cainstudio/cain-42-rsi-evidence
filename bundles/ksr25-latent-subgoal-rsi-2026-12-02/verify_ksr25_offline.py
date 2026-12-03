"""KSR-25 standalone offline verifier (no CAIN imports).

Two modes:

    python3 -I verify_ksr25_offline.py <bundle_dir>
    python3 -I verify_ksr25_offline.py <KSR25_RESULTS.json>

Bundle mode checks MANIFEST.json, MERKLE_ROOT.txt, SIGNATURE.json and then the
record. Record mode checks the report's own arithmetic: arm means recomputed
from rows, charged parity, primary = mean(depth2, depth3), paired means and
every hypothesis decision. It does NOT re-execute the substrate.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"
ARM_SCALE = {"FROZEN": 1, "FROZEN_2X": 2, "RESERVE": 1, "SG": 1, "SG_RANDOM": 1, "SG_2X": 2}
REQUIRED = (
    "MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json",
    "KSR25_FREEZE.json", "KSR25_RESULTS.json", "KSR25_REPORT.json",
    "KSR25_REPORT.md", "KSR25_GATES.json", "KSR25_TAMPER.json",
    "verify_ksr25_offline.py",
)


def sha256_file(p: str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def merkle_root(file_hashes: dict[str, str]) -> str:
    if not file_hashes:
        return hashlib.sha256(b"").hexdigest()
    layer = [
        hashlib.sha256(b"\x00" + f"{k}:{v}".encode("utf-8")).digest()
        for k, v in sorted(file_hashes.items())
    ]
    while len(layer) > 1:
        nxt = []
        for i in range(0, len(layer), 2):
            if i + 1 < len(layer):
                nxt.append(hashlib.sha256(b"\x01" + layer[i] + layer[i + 1]).digest())
            else:
                nxt.append(layer[i])
        layer = nxt
    return layer[0].hex()


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def _decide(st, sesoi, direction):
    if direction == "non_inferior":
        return "CONFIRMED_NONINFERIOR" if st["ci95"][0] > -sesoi else "NOT_CONFIRMED"
    if st["p_one_sided"] < 0.05:
        if st["mean"] >= sesoi:
            return "CONFIRMED_DECISION_GRADE" if st["mde80"] <= sesoi else "CONFIRMED_UNDERPOWERED"
        if st["mean"] < 0:
            return "NEGATIVE"
        return "SIGNIFICANT_BELOW_SESOI"
    return "UNDERPOWERED" if st["mde80"] > sesoi else "INFORMATIVE_NULL"


def verify_record(rep: dict, base_dir: str) -> tuple[bool, list[str]]:
    checks: list[str] = []

    def ok(name, cond):
        checks.append(f"{'PASS' if cond else 'FAIL'} {name}")
        return bool(cond)

    all_ok = True
    all_ok &= ok("schema", rep.get("schema") in ("cain42.ksr25.dev-report.v1", "cain42.ksr25.report.v1"))
    all_ok &= ok("status_line", rep.get("status_line") == STATUS_LINE)
    note = rep.get("note", "")
    all_ok &= ok("sealed_or_dev_label", ("NOT SEALED" in note) or ("PENDING OMEGA SEAL" in note))

    freeze_path = os.path.join(base_dir, "KSR25_FREEZE.json")
    if rep.get("freeze_sha256") and os.path.exists(freeze_path):
        all_ok &= ok("freeze_sha256", sha256_file(freeze_path) == rep["freeze_sha256"])
        fz = json.load(open(freeze_path, encoding="utf-8"))
        all_ok &= ok("freeze_has_hypotheses_sha", bool(fz.get("hypotheses_sha256")))
        all_ok &= ok("freeze_salts_match", list(fz.get("primary_salts", [])) == list(rep.get("salts", [])))

    rows = rep["rows"]
    by_arm: dict[str, list[dict]] = {}
    for r in rows:
        by_arm.setdefault(r["arm"], []).append(r)

    for arm, rs in by_arm.items():
        all_ok &= ok(f"{arm}:charged_parity", all(r["charged_evals"] == 1120 * ARM_SCALE[arm] for r in rs))
        all_ok &= ok(f"{arm}:useful_le_charged", all(0 < r["useful_evals"] <= r["charged_evals"] for r in rs))
        all_ok &= ok(f"{arm}:primary_is_mean_d2_d3",
                     all(abs(r["sealed_primary"] - (r["sealed_depth2"] + r["sealed_depth3"]) / 2) < 1e-6 for r in rs))

    for arm, s in rep["arms"].items():
        rs = by_arm[arm]
        field = {"primary": "sealed_primary", "depth2": "sealed_depth2",
                 "depth3": "sealed_depth3", "transfer": "sealed_transfer"}
        for key, f in field.items():
            all_ok &= ok(f"{arm}:{key}_mean", abs(s[key] - _mean([r[f] for r in rs])) < 1e-6)

    index = {(r["salt"], r["world_id"], r["arm"]): r for r in rows}
    for h in rep["hypotheses"]:
        if h.get("gate"):
            all_ok &= ok(f"{h['id']}:gate_pending", h["status"] == "PENDING_SEALED_RUN")
            continue
        a, b = [x.strip() for x in h["contrast"].split("-")]
        diffs = []
        for salt in rep["salts"]:
            for wid in range(rep["worlds_per_salt"]):
                diffs.append(index[(salt, wid, a)][h["endpoint"]] - index[(salt, wid, b)][h["endpoint"]])
        all_ok &= ok(f"{h['id']}:n", h["stats"]["n"] == len(diffs))
        all_ok &= ok(f"{h['id']}:paired_mean", abs(h["stats"]["mean"] - _mean(diffs)) < 1e-6)
        all_ok &= ok(f"{h['id']}:decision", h["status"] == _decide(h["stats"], h["sesoi"], h.get("direction", "greater")))
    return bool(all_ok), checks


def verify_bundle(d: str) -> tuple[bool, list[str]]:
    checks: list[str] = []
    all_ok = True

    def ok(name, cond, detail=""):
        nonlocal all_ok
        checks.append(f"{'PASS' if cond else 'FAIL'} {name}" + (f" ({detail})" if detail else ""))
        all_ok = all_ok and bool(cond)

    for f in REQUIRED:
        ok(f"bundle:{f}", os.path.isfile(os.path.join(d, f)))

    manifest = json.load(open(os.path.join(d, "MANIFEST.json"), encoding="utf-8"))
    ok("bundle:manifest_schema", manifest.get("schema") == "cain42.ksr25.manifest.v1")
    declared = manifest.get("files", {})
    actual = {
        os.path.relpath(os.path.join(root, f), d).replace(os.sep, "/"): sha256_file(os.path.join(root, f))
        for root, _, fs in os.walk(d) for f in fs
        if f not in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json")
    }
    ok("bundle:file_set", set(declared) == set(actual), f"{len(actual)} files")
    ok("bundle:file_hashes", all(actual.get(k) == v for k, v in declared.items()))
    root = merkle_root(declared)
    ok("bundle:merkle_root", open(os.path.join(d, "MERKLE_ROOT.txt")).read().strip() == root)

    sig = json.load(open(os.path.join(d, "SIGNATURE.json"), encoding="utf-8"))
    payload = f"{manifest.get('bundle_name')}:{root}:{sha256_file(os.path.join(d, 'MANIFEST.json'))}".encode()
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key_hex"])).verify(
            bytes.fromhex(sig["signature_hex"]), payload)
        sig_ok = True
    except Exception:
        sig_ok = False
    ok("bundle:signature", sig_ok)

    rep = json.load(open(os.path.join(d, "KSR25_RESULTS.json"), encoding="utf-8"))
    rec_ok, rec_checks = verify_record(rep, d)
    checks.extend(rec_checks)
    all_ok = all_ok and rec_ok
    return all_ok, checks


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: verify_ksr25_offline.py <bundle_dir | KSR25_RESULTS.json>")
        return 2
    target = sys.argv[1]
    if os.path.isdir(target):
        ok, checks = verify_bundle(target)
    else:
        rep = json.load(open(target, encoding="utf-8"))
        ok, checks = verify_record(rep, os.path.dirname(os.path.abspath(target)))
    for c in checks:
        print(c)
    print(f"\n{sum(1 for c in checks if c.startswith('PASS'))}/{len(checks)} checks pass")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
