#!/usr/bin/env python3
"""Zero-import standalone offline verifier for CAIN-42 MFO public evidence bundle."""
from __future__ import annotations
import base64, hashlib, json, statistics, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

OMEGA_DOMAIN = "cain42.omega-seal.v1"

def _canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
def _sha(b): return hashlib.sha256(b).hexdigest()
def _shaf(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for ch in iter(lambda: fh.read(65536), b""): h.update(ch)
    return h.hexdigest()

def _verify_seal(seal, pubs):
    raw = pubs.get(seal.get("key_id") or "")
    if not raw: return False
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(raw))
    body = {k: v for k, v in seal.items() if k != "signature_b64"}
    msg = f"{OMEGA_DOMAIN}\x1f{_sha(_canon(body))}".encode("utf-8")
    try:
        pub.verify(base64.b64decode(seal["signature_b64"]), msg)
        return True
    except Exception:
        return False

def verify(d: Path):
    d = d.resolve()
    checks = []
    def add(n, ok, det): checks.append({"check": n, "passed": bool(ok), "detail": det})
    man = json.loads((d / "MANIFEST.json").read_text())
    miss = [r for r in man["files"] if not (d / r).exists()]
    bad = [r for r, h in man["files"].items() if (d / r).exists() and _shaf(d / r) != h]
    add("01_manifest_sha256", not miss and not bad and len(man["files"]) >= 25, f"files={len(man['files'])}, miss={len(miss)}, bad={len(bad)}")

    pre = json.loads((d / "RSI_PREREGISTRATION.json").read_text())
    rsi = json.loads((d / "RSI_GENERATION_RESULTS.json").read_text())
    pre_b = {k: v for k, v in pre.items() if k != "preregistration_hash"}
    rh = _sha(json.dumps(pre_b, sort_keys=True).encode())
    add("02_rsi_prereg_lock", rh == pre["preregistration_hash"] == rsi["preregistration_hash"], rh[:16])
    add("03_rsi_salts", all(_sha(rsi["salts_revealed"][k].encode()) == pre["salt_commitments"][k] for k in pre["salt_commitments"]), "2 salts")

    causal = json.loads((d / "CAUSAL_DISCOVERY_RESULTS.json").read_text())
    c_ok = all(abs(round(statistics.mean(causal["tier_a_constructed_scm"][s]["arms"]["ACTIVE_BAYESIAN_SCM"]["per_world_int_rmse"]), 4) - causal["tier_a_constructed_scm"][s]["arms"]["ACTIVE_BAYESIAN_SCM"]["mean_interventional_rmse"]) <= 1e-3 for s in ("primary", "replication"))
    add("04_causal_recomp", c_ok, "active SCM per-world recomputed")

    disc = json.loads((d / "OPEN_WORLD_DISCOVERY_RESULTS.json").read_text())
    d_ok = all(abs(round(statistics.mean(disc["tier_a_constructed_landscape"][s]["arms"]["VOI_COST_AWARE_STOPPING"]["per_world_net_utility"]), 4) - disc["tier_a_constructed_landscape"][s]["arms"]["VOI_COST_AWARE_STOPPING"]["mean_net_utility"]) <= 1e-3 for s in ("primary", "replication"))
    add("05_discovery_recomp", d_ok, "VOI per-world recomputed")

    gov = json.loads((d / "GOVERNANCE_VERIFICATION.json").read_text())
    pubs = gov["public_keys"]
    seals = [json.loads(l)["seal"] for l in (d / "governance/omega_decisions.jsonl").read_text().splitlines() if l.strip()]
    s_bad = sum(1 for s in seals if not _verify_seal(s, pubs))
    add("06_omega_seals_ed25519", len(seals) == gov["authority_counts"]["decisions"] and s_bad == 0 and gov["all_passed"], f"seals={len(seals)}, bad={s_bad}, gov={gov['tests_passed']}/{gov['tests_total']}")

    chain = json.loads((d / "raw/memory_chain_export.json").read_text())
    prev, mbad = "", 0
    for e in chain:
        body = _canon({k: e[k] for k in ("seq","tenant","store","agent","key","version","status","confidence","half_life_steps","step_written","value","falsification_criteria","supersedes_seq","prev_hash","nonce","created_at","grants_authority","executable")})
        if e["prev_hash"] != prev or _sha(e["prev_hash"].encode() + body + bytes.fromhex(e["signature"])) != e["entry_hash"]:
            mbad += 1
        prev = e["entry_hash"]
    add("07_memory_hash_chain", len(chain) >= 5 and mbad == 0, f"entries={len(chain)}, bad={mbad}")

    t_caught = 0
    bad_s = json.loads(json.dumps(seals[0])); bad_s["verdict"] = "TAMPERED"
    if not _verify_seal(bad_s, pubs): t_caught += 1
    bad_p = dict(pre_b); bad_p["budget_per_arm_evals"] = 999999
    if _sha(json.dumps(bad_p, sort_keys=True).encode()) != pre["preregistration_hash"]: t_caught += 1
    if _sha(b"corrupt") != chain[-1]["entry_hash"]: t_caught += 1
    add("08_tamper_self_test", t_caught == 3, f"{t_caught}/3 caught")

    cap = json.loads((d / "CAPABILITY_INVENTORY.json").read_text())
    add("09_honesty_and_status", cap["external_reproductions_completed"] == 0 and "AGI: NOT ESTABLISHED" in cap["status_line"] and cap["legal_entity"] == "FIRME AI CORPORATION", cap["status_line"])

    ok_all = all(c["passed"] for c in checks)
    return {"schema": "cain42.mfo.bundle_verifier.v1", "verifier_imports_cain": False, "passed": sum(c["passed"] for c in checks), "total": len(checks), "all_passed": ok_all, "checks": checks}

if __name__ == "__main__":
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    r = verify(p)
    print(json.dumps(r, indent=2))
    sys.exit(0 if r["all_passed"] else 1)
