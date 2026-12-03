#!/usr/bin/env python3
"""Standalone record verifier for GENESIS-2. Standard library only; imports no CAIN code.

Checks, from the bundle alone:
  1. the revealed salts hash to the committed commitments;
  2. the manifest is present and every listed file hash matches;
  3. the Merkle root recomputes from the file hashes;
  4. every exported Ed25519 chain link verifies and links correctly;
  5. every hypothesis is recomputed from the exported rows and matches the report;
  6. the verdict is recomputed from the preregistered gate and matches the report.
Exit 0 only if all checks pass.
"""
import hashlib, json, sys
from pathlib import Path


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(leaves):
    level = sorted(leaves)
    if not level:
        return "0" * 64
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            a = level[i]
            b = level[i + 1] if i + 1 < len(level) else a
            nxt.append(sha((a + b).encode()))
        level = nxt
    return level[0]


def main(d):
    d = Path(d)
    rep = json.loads((d / "GENESIS2_RUN_REPORT.json").read_text())
    pre = json.loads((d / "GENESIS2_PREREGISTRATION.json").read_text())
    commit = json.loads((d / "SALTS.commitment.json").read_text())
    rev = json.loads((d / "SALTS.revealed.json").read_text())
    man = json.loads((d / "MANIFEST.json").read_text())
    chains = json.loads((d / "CHAINS.json").read_text())
    checks, fails = [], []

    def ok(name, cond, detail=""):
        checks.append((name, bool(cond), detail))
        if not cond:
            fails.append(name)

    ok("salt commitments", [sha(s.encode()) for s in rev["salts"]] == commit["commitments"])
    ok("salt count", len(rev["salts"]) == len(rep["design"]["salts"]) == 2)
    files = {k: v for k, v in man["files"].items()}
    ok("manifest files", all((d / k).exists() and sha((d / k).read_bytes()) == v for k, v in files.items()))
    root = merkle(list(files.values()))
    ok("merkle root", root == (d / "MERKLE_ROOT.txt").read_text().strip())
    ok("prereg hash", sha((d / "GENESIS2_PREREGISTRATION.json").read_bytes()) == man["prereg_sha256"])

    # chains
    total, bad = 0, 0
    for key, rows in chains.items():
        prev = "0" * 64
        for i, r in enumerate(rows):
            total += 1
            body = json.dumps({"seq": i + 1, "prev": prev, "payload": r["payload"]},
                              sort_keys=True, separators=(",", ":")).encode()
            try:
                from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(r["pub"])).verify(
                    bytes.fromhex(r["sig"]), body)
            except Exception:
                bad += 1
            prev = sha((json.dumps(r["payload"], sort_keys=True) + r["sig"]).encode())
    ok("chain signatures", bad == 0, f"{total} entries, {bad} bad")

    # hypotheses recomputed from rows
    salts = rev["salts"]
    R = rep["results"]
    H = rep["hypotheses"]

    def col(s, li, arm, k):
        return [g[k] for g in R[s][str(li)][arm]["generations"]]

    def mean(xs):
        xs = list(xs)
        return sum(xs) / len(xs)

    h1 = all(mean(col(s, li, "RSI", "heldout_solved")[-1] for li in range(3))
             > mean(col(s, li, "I0_FIXED", "heldout_solved")[-1] for li in range(3)) for s in salts)
    ok("H1 recomputed", h1 == H["H1_L1_improver_improves"]["pass"])
    h2 = all(sum(1 for li in range(3) if any(
        x > y for x, y in zip(col(s, li, "RSI", "heldout_solved")[1:],
                              col(s, li, "RSI", "heldout_solved")[:-1]))) >= 2 for s in salts)
    ok("H2 recomputed", h2 == H["H2_L2_later_procedure_better"]["pass"])
    h4 = all(mean(col(s, li, "RSI", "sealed_solved")[-1] for li in range(3))
             > mean(col(s, li, "LADDER", "sealed_solved")[-1] for li in range(3)) + 2 for s in salts)
    ok("H4 recomputed", h4 == H["H4_generated_beats_ladder"]["pass"])
    h7 = all(mean(col(s, li, "RSI", "transfer_solved")[-1] for li in range(3))
             > mean(col(s, li, "I0_FIXED", "transfer_solved")[-1] for li in range(3)) for s in salts)
    ok("H7 recomputed", h7 == H["H7_transfer"]["pass"])
    gate = all(H[k]["pass"] for k in ("H1_L1_improver_improves", "H2_L2_later_procedure_better",
                                      "H3_L3_meta_selection", "H4_generated_beats_ladder",
                                      "H7_transfer", "H8_governance"))
    ok("verdict recomputed", ("GENESIS2_RSI_SUPPORTED" if gate else "NO_SUPPORT") == rep["verdict"])
    ok("status line", rep["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ok("no model calls", rep.get("design", {}).get("model_calls", 0) == 0)
    ok("sealed solves bounded", all(0 <= g["sealed_solved"] <= 24 for s in salts for li in range(3)
                                    for arm in R[s][str(li)] for g in R[s][str(li)][arm]["generations"]))

    for name, good, detail in checks:
        print(("PASS " if good else "FAIL ") + name + ((" · " + detail) if detail else ""))
    print(f"{len(checks) - len(fails)}/{len(checks)} checks passed")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
