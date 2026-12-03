#!/usr/bin/env python3
"""Standalone verifier for LER-2. Imports no CAIN code."""
import hashlib, json, sys
from pathlib import Path

GATES = ("old", "m100", "m125", "n24")


def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(files):
    leaves = sorted(sha(p.read_bytes()) for p in files)
    while len(leaves) > 1:
        if len(leaves) % 2: leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0] if leaves else sha(b"")


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def main() -> int:
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks, failed = [], []
    def check(n, ok):
        checks.append(n)
        if not ok: failed.append(n)

    pre = json.loads((d / "LER2_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "LER2_ENGINE_FREEZE.json").read_text())
    rows = json.loads((d / "LER2_SEALED_ROWS.json").read_text())["rows"]
    rep = json.loads((d / "LER2_SEALED_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.revealed.json").read_text())["salts"]

    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    check("salt commitment", sha(json.dumps(salts).encode()) == pre["salt_commitment"])
    check("salts used", sorted({r["salt"] for r in rows}) == sorted(salts))
    check("lineages", all(len({r["lineage"] for r in rows if r["salt"] == s}) == 12 for s in salts))
    check("arms", sorted({a for r in rows for a in r["arms"]}) == sorted(pre["design"]["arms"]))
    check("engine hashes", all(len(v) == 64 for v in frz["files"].values()))

    s = {}
    for arm in pre["design"]["arms"]:
        xs = [r["arms"][arm] for r in rows]
        s[arm] = {"cum": mean([x["cum_true"] for x in xs]),
                  "evals": mean([x["total_evals"] for x in xs]),
                  "acc": mean([1.0 if x["chosen_ok"] else 0.0 for x in xs])}
        s[arm]["eff"] = 10000.0 * s[arm]["cum"] / s[arm]["evals"]
    check("summary recomputes", all(abs(s[a]["cum"] - rep["summary"][a]["mean_cum_true"]) < 1e-9
                                    and abs(s[a]["acc"] - rep["summary"][a]["selection_accuracy"]) < 1e-9
                                    for a in pre["design"]["arms"]))
    screen = [a for a in s if a.startswith("screen_")]
    best = max(s[a]["acc"] for a in screen)
    identifiable = best >= 0.90
    economic = any(s[a]["eff"] >= s["supplied"]["eff"] - 0.05 for a in screen)
    v = ("DISCOVERY_ECONOMIC" if economic else
         "DISCOVERY_IDENTIFIABLE_BUT_UNECONOMIC" if identifiable else "DISCOVERY_NOT_IDENTIFIABLE")
    check("verdict rule", v == rep["verdict"])
    check("status line", rep["status"] == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED")
    check("no model calls", rep["model_calls"] == 0)
    check("budgets", all(0 < p["total_evals"] for r in rows for p in r["arms"].values()))

    man = json.loads((d / "MANIFEST.json").read_text())
    files = sorted(p for p in d.iterdir() if p.is_file() and p.name not in
                   ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    h = {p.name: sha(p.read_bytes()) for p in files}
    check("manifest file set", set(h) == set(man["files"]))
    check("manifest file hashes", h == man["files"])
    check("merkle root", merkle(files) == man["merkle_root"])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        b = {k: v for k, v in man.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(b))
        sok = True
    except Exception:
        sok = False
    check("manifest signature", sok)
    out = {"checks": len(checks), "passed": len(checks) - len(failed), "failed": failed,
           "verdict": rep["verdict"], "summary": s}
    (d / "VERIFICATION_RESULTS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"checks": out["checks"], "passed": out["passed"], "failed": failed,
                      "verdict": rep["verdict"]}, indent=1))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
