#!/usr/bin/env python3
"""Standalone record verifier for ACT-1 (stdlib only, no CAIN imports)."""
import hashlib, json, sys
from pathlib import Path


def sha(b): return hashlib.sha256(b).hexdigest()


def merkle(leaves):
    level = sorted(leaves)
    if not level: return "0" * 64
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]; b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(sha((a + b).encode()))
        level = nxt
    return level[0]


def main(d):
    d = Path(d)
    rep = json.loads((d / "ACT1_RUN_REPORT.json").read_text())
    man = json.loads((d / "MANIFEST.json").read_text())
    chains = json.loads((d / "CHAINS.json").read_text())
    checks, fails = [], []
    def ok(n, c, detail=""):
        checks.append((n, bool(c), detail))
        if not c: fails.append(n)

    ok("manifest files", all((d / k).exists() and sha((d / k).read_bytes()) == v
                             for k, v in man["files"].items()))
    ok("merkle root", merkle(list(man["files"].values())) == (d / "MERKLE_ROOT.txt").read_text().strip())
    total = bad = 0
    for key, rows in chains.items():
        prev = "0" * 64
        for i, r in enumerate(rows):
            total += 1
            body = json.dumps({"seq": i + 1, "prev": prev, "payload": r["payload"]},
                              sort_keys=True, separators=(",", ":")).encode()
            try:
                from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(r["pub"])).verify(bytes.fromhex(r["sig"]), body)
            except Exception:
                bad += 1
            prev = sha((json.dumps(r["payload"], sort_keys=True) + r["sig"]).encode())
    ok("chain signatures", bad == 0, f"{total} entries, {bad} bad")

    def metrics(m):
        tp, fp, fn = m["tp"], m["fp"], m["fn"]
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        f = 2 * p * r / (p + r) if p + r else 0.0
        return p, r, f

    vp, vr, vf = metrics(rep["gate"]["verify"])
    fp_, fr_, ff = metrics(rep["would_score_if_forced"])
    ok("verify F1 recomputed", abs(vf - rep["gate"]["verify"]["f1"]) < 1e-9)
    ok("forced F1 recomputed", abs(ff - rep["would_score_if_forced"]["f1"]) < 1e-9)
    ok("admission decision", rep["gate"]["admitted"] == (vf >= rep["gate"]["f1_floor"]))
    ok("H5 refusal correct", rep["hypotheses"]["H5_refusal_is_correct"]["pass"] == (not rep["gate"]["admitted"]))
    ok("status line", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ok("ip_hash never selected", rep["data"]["ip_hash_selected"] is False and
       "ip_hash" not in rep["data"]["columns_selected"])
    ok("sealed not applied when refused",
       rep["gate"]["admitted"] or rep["sealed"].get("not_applied") is True)
    ok("model calls", rep.get("design", {}).get("model_calls", 0) == 0)
    for n, c, det in checks:
        print(("PASS " if c else "FAIL ") + n + ((" · " + det) if det else ""))
    print(f"{len(checks)-len(fails)}/{len(checks)} checks passed")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
