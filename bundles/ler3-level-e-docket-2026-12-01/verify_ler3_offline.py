#!/usr/bin/env python3
"""Standalone verifier for LER-3. Imports no CAIN code."""
import hashlib, json, math, statistics as st, sys
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

def merkle(fs):
    lv = sorted(sha(p.read_bytes()) for p in fs)
    while len(lv) > 1:
        if len(lv) % 2: lv.append(lv[-1])
        lv = [sha((lv[i] + lv[i + 1]).encode()) for i in range(0, len(lv), 2)]
    return lv[0] if lv else sha(b"")

def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks, bad = [], []
    def c(n, ok):
        checks.append(n)
        if not ok: bad.append(n)
    rep = json.loads((d / "LER3_RUN_REPORT.json").read_text())
    rows = json.loads((d / "LER3_ROWS.json").read_text())
    m = rep["measurements"]
    sd = st.pstdev(rows["per_world"])
    c("per-world sd recomputes", abs(sd - m["per_world_true_sd"]) < 1e-3)
    c("per-world count", len(rows["per_world"]) == m["n_worlds_observed"])
    head = rows["headroom"]
    c("headroom recomputes", abs(st.mean(v["gain"] for v in head.values()) - m["conditioning_headroom_per_world"]) < 1e-3)
    rpc = math.ceil((0.64 / 0.025) ** 2)
    c("diagnostic rows", rpc == m["diagnostic_rows_per_candidate"])
    c("diagnostic evaluations", rpc * 40 == m["diagnostic_pilot_evaluations"])
    c("n for 0.10", math.ceil((2.801585 * sd / 0.10) ** 2) == m["required_n_for_0.10_effect"])
    c("net gain", abs((m["conditioning_headroom_per_world"] - m["pilot_cost_in_true_per_generation"]["required_26000"]) - m["net_expected_gain_at_required_pilot"]) < 1e-6)
    c("verdict", rep["verdict"] == "LEVEL_E_BLOCKED")
    c("status line", rep["status"] == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED")
    c("no model calls", rep["model_calls"] == 0)
    c("blockers", len(rep["blockers"]) >= 3)
    man = json.loads((d / "MANIFEST.json").read_text())
    fs = sorted(p for p in d.iterdir() if p.is_file() and p.name not in
                ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    h = {p.name: sha(p.read_bytes()) for p in fs}
    c("manifest file set", set(h) == set(man["files"]))
    c("manifest hashes", h == man["files"])
    c("merkle", merkle(fs) == man["merkle_root"])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        b = {k: v for k, v in man.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(b))
        ok = True
    except Exception:
        ok = False
    c("signature", ok)
    out = {"checks": len(checks), "passed": len(checks) - len(bad), "failed": bad, "verdict": rep["verdict"]}
    (d / "VERIFICATION_RESULTS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0 if not bad else 1

if __name__ == "__main__":
    raise SystemExit(main())
