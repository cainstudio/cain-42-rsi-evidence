#!/usr/bin/env python3
"""E268 standalone verifier — record level, imports no CAIN code.

Recomputes every arm count and accuracy from the per-world rows and checks the
preregistration hash, salt commitment, hypotheses and the honest verdict.
It does not re-execute the solver or generator (source withheld under the IP rule).
"""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ARMS = ["z3_exact", "exact_cover", "consistent_greedy", "accuracy_greedy", "table", "random"]


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    if not leaves:
        return sha(b"")
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
    return leaves[0]


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:250]})

    man = json.loads((B / "E268_MANIFEST.json").read_text())
    ck("status", man.get("status") == S)
    ck("label", man.get("label") == "COMPLETE_SOLVER_DIAGNOSTIC")
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("signature", True)
    except Exception as ex:
        ck("signature", False, ex)
    files = man.get("files", {})
    ck("files", all((B / k).exists() for k in files))
    ck("hashes", not [k for k, h in files.items() if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))

    pre = json.loads((B / "E268_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E268_PREREGISTRATION_FREEZE.json").read_text())
    ck("prereg frozen", sha((B / "E268_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    salt = json.loads((B / "E268_SALT_REVEALED.json").read_text())["salt"]
    ck("salt commitment", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k] for k, v in salt.items()))

    rows = json.loads((B / "E268_ROWS.json").read_text())
    counts = {}
    for name in sorted({r["set"] for r in rows}):
        rs = [r for r in rows if r["set"] == name]
        counts[name] = {a: sum(r["exact"][a] for r in rs) for a in ARMS}
    ck("primary rows", len([r for r in rows if r["set"] == "primary_primary"]) == 48)
    ck("secondary rows", len([r for r in rows if r["set"] == "primary_secondary"]) == 48)
    ck("replication rows", len([r for r in rows if r["set"] == "replication_primary"]) == 24)
    ck("Z3 primary 48/48", counts["primary_primary"]["z3_exact"] == 48)
    ck("Z3 secondary 37/48", counts["primary_secondary"]["z3_exact"] == 37)
    ck("Z3 replication 24/24", counts["replication_primary"]["z3_exact"] == 24)
    ck("heuristic primary 48/48", counts["primary_primary"]["exact_cover"] == 48)
    ck("heuristic secondary 42/48", counts["primary_secondary"]["exact_cover"] == 42)
    ck("accuracy-greedy 43/48", counts["primary_primary"]["accuracy_greedy"] == 43)
    ck("table 0/48", counts["primary_primary"]["table"] == 0)
    ck("random 0/48", counts["primary_primary"]["random"] == 0)

    res = json.loads((B / "E268_RESULTS.json").read_text())
    H = res["hypotheses"]
    ck("verdict honest", res["verdict"] == "NOT_SUPPORTED")
    ck("H1 supported", H["H1_primary_exact"]["verdict"] == "SUPPORTED")
    ck("H2 supported", H["H2_beats_accuracy_greedy"]["verdict"] == "SUPPORTED")
    ck("H3 not supported", H["H3_secondary_exact"]["verdict"] == "NOT_SUPPORTED")
    ck("H4 supported", H["H4_replication"]["verdict"] == "SUPPORTED")
    ck("H5 not supported", H["H5_search_bottleneck"]["verdict"] == "NOT_SUPPORTED")
    ck("H6 supported", H["H6_checkpoint_resume"]["verdict"] == "SUPPORTED")
    ck("external review blocked", H["H7_external_review"]["verdict"] == "BLOCKED")
    ck("all failures are selection", res["failure_taxonomy"] == {"MULTIPLE_COVERS_RANKING": 11})
    ck("exploratory 3/11", res["exploratory"]["tested"] == 11 and res["exploratory"]["recovered_300"] == 3)
    ck("reviewer registry empty", json.loads((B / "E268_REVIEWER_REGISTRY.json").read_text())["status"] == "NOT_OBTAINED")

    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e268.verify.v1", "checks": len(c), "passed": passed,
                      "failed": [x for x in c if not x["ok"]], "counts": counts,
                      "verdict": res["verdict"], "external_review": "NOT_OBTAINED"}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
