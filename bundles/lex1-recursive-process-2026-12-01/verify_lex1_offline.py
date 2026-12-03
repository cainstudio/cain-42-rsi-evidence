#!/usr/bin/env python3
"""Standalone LEX-1 record verifier (stdlib + cryptography; no CAIN imports).

Recomputes arm means, every hypothesis (paired mean, sd, MDE80, one-sided p),
the verdict, the salt commitment, the manifest signature and the Merkle root.
It does not re-execute the engine (source withheld): record-level verification.
"""
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

SESOI, ALPHA = 0.05, 0.05


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(files):
    leaves = sorted(sha(p.read_bytes()) for p in files)
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0] if leaves else sha(b"")


def tcrit(df, z):
    g1 = (z ** 3 + z) / 4
    g2 = (5 * z ** 5 + 16 * z ** 3 + 3 * z) / 96
    return z + g1 / df + g2 / df ** 2


def hyp(d):
    n = len(d)
    m = sum(d) / n
    sd = statistics.stdev(d) if n > 2 else 0.0
    mde = (tcrit(n - 1, 1.6448536269514722) + tcrit(n - 1, 0.8416212335729143)) * sd / math.sqrt(n)
    p = 0.5 * math.erfc((m / (sd / math.sqrt(n))) / math.sqrt(2)) if sd else (0.0 if m > 0 else 1.0)
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "mde80": round(mde, 6),
            "p": p, "supported": bool(m >= SESOI and p < ALPHA)}


def main(root):
    b = Path(root)
    rep = json.loads((b / "LEX1_SEALED_RUN_REPORT.json").read_text())
    rows = json.loads((b / "LEX1_ROWS.json").read_text())
    pre = json.loads((b / "LEX1_PREREGISTRATION.json").read_text())
    salts = json.loads((b / "SALTS.revealed.json").read_text())["salts"]
    commit = json.loads((b / "SALTS.commitment.json").read_text())["commitment_sha256"]
    man = json.loads((b / "MANIFEST.json").read_text())
    checks = []

    def ck(n, ok):
        checks.append((n, bool(ok)))

    ck("salt commitment", sha(canon(salts)) == commit)
    ck("prereg sesoi", pre["decision_rule"]["sesoi"] == SESOI)
    ck("model calls 0", rep["model_calls"] == 0 and pre["model_calls"] == 0)
    ck("report salts", sorted(rep["salts"]) == sorted(salts))
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex((b / "PUBKEY.txt").read_text().strip()))
        pk.verify(bytes.fromhex(man["signature"]), canon(man["body"]))
        ck("manifest signature", True)
    except Exception:
        ck("manifest signature", False)
    files = [b / f for f in man["body"]["files"]]
    ck("all declared files present", all(p.exists() for p in files))
    ck("merkle root", merkle(files) == (b / "MERKLE_ROOT.txt").read_text().strip())
    ck("engine withheld", man["body"].get("engine_withheld") is True)

    def arr(s, arm):
        return [r["sealed"][arm] for r in rows if r["salt"] == s]

    pool = lambda a, c: [x - y for s in salts for x, y in zip(arr(s, a), arr(s, c))]
    got = {"H1": hyp(pool("A1", "A0")), "H2": hyp(pool("A2", "C2")),
           "H3": hyp(pool("A3", "A2")), "H4": hyp(pool("A2", "CM")),
           "H5": hyp(pool("A2", "RAND_MEAN"))}
    keymap = {"H1": "H1_A1_gt_A0", "H2": "H2_A2_gt_C2", "H3": "H3_A3_gt_A2",
              "H4": "H4_A2_gt_CM", "H5": "H5_A2_gt_RAND"}
    for k, v in got.items():
        r = rep["hypotheses"][keymap[k]]
        ck(f"{k} mean", abs(v["mean"] - r["mean"]) < 1e-5)
        ck(f"{k} mde", abs(v["mde80"] - r["mde80"]) < 0.02)
        ck(f"{k} support", v["supported"] == r["supported"])
    repl = all(hyp([x - y for x, y in zip(arr(s, "A2"), arr(s, "C2"))])["supported"] for s in salts)
    ck("H6 replication", repl == rep["hypotheses"]["H6_replication"]["supported"])
    level_e = bool(got["H2"]["supported"] and repl and got["H5"]["supported"])
    want = "SUPPORTED" if level_e else ("PARTIAL" if any(got[k]["supported"] for k in ("H1", "H2", "H3")) else "NOT_SUPPORTED")
    ck("verdict", rep["level_e"] == want)
    for arm in ("A0", "A1", "A2", "A3", "C2", "CM", "RAND_MEAN"):
        for s in salts:
            a = arr(s, arm)
            ck(f"mean {arm} {s}", abs(round(sum(a) / len(a), 6) - rep["per_salt"][s][arm]) < 1e-5)
    ok = all(x[1] for x in checks)
    out = {"schema": "cain42.lex1.verify.v1", "checks": len(checks),
           "passed": sum(1 for x in checks if x[1]), "all_ok": ok,
           "verdict": rep["verdict"], "results": [{"check": n, "ok": o} for n, o in checks]}
    (b / "LEX1_VERIFICATION_RESULTS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("checks", "passed", "all_ok", "verdict")}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
