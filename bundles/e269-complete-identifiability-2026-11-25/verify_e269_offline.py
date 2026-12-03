#!/usr/bin/env python3
"""E269 standalone verifier — record level, imports no CAIN code."""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ARMS = ["complete_active", "complete_passive", "z3_20", "z3_300", "exact_cover", "accuracy_greedy", "table", "random"]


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

    man = json.loads((B / "E269_MANIFEST.json").read_text())
    ck("status", man.get("status") == S)
    ck("label", man.get("label") == "COMPLETE_IDENTIFIABILITY")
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

    pre = json.loads((B / "E269_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E269_PREREGISTRATION_FREEZE.json").read_text())
    ck("prereg frozen", sha((B / "E269_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"])
    salt = json.loads((B / "E269_SALT_REVEALED.json").read_text())["salt"]
    ck("salt commitment", all(sha(bytes.fromhex(v)) == pre["salt_commitment_sha256"][k] for k, v in salt.items()))

    rows = json.loads((B / "E269_ROWS.json").read_text())
    counts = {}
    for name in sorted({r["set"] for r in rows}):
        rs = [r for r in rows if r["set"] == name]
        counts[name] = {a: sum(r["exact"][a] for r in rs) for a in ARMS}
    ck("primary rows", len([r for r in rows if r["set"] == "primary_primary"]) == 48)
    ck("secondary rows", len([r for r in rows if r["set"] == "primary_secondary"]) == 48)
    ck("replication rows", len([r for r in rows if r["set"] == "replication_primary"]) == 24)
    ck("active primary 48/48", counts["primary_primary"]["complete_active"] == 48)
    ck("active secondary 48/48", counts["primary_secondary"]["complete_active"] == 48)
    ck("active replication 24/24", counts["replication_primary"]["complete_active"] == 24)
    ck("passive secondary 39/48", counts["primary_secondary"]["complete_passive"] == 39)
    ck("z3_20 secondary 44/48", counts["primary_secondary"]["z3_20"] == 44)
    ck("z3_300 secondary 42/48", counts["primary_secondary"]["z3_300"] == 42)
    ck("heuristic secondary 42/48", counts["primary_secondary"]["exact_cover"] == 42)
    ck("accuracy-greedy 34/48", counts["primary_secondary"]["accuracy_greedy"] == 34)
    ck("table 0", counts["primary_secondary"]["table"] == 0)
    ck("random 0", counts["primary_secondary"]["random"] == 0)

    res = json.loads((B / "E269_RESULTS.json").read_text()); H = res["hypotheses"]
    ck("verdict honest", res["verdict"] == "NOT_SUPPORTED")
    ck("H1 supported", H["H1_active_secondary"]["verdict"] == "SUPPORTED")
    ck("H2 NOT_SUPPORTED", H["H2_beats_capped_z3"]["verdict"] == "NOT_SUPPORTED")
    ck("H2 p 0.0625", H["H2_beats_capped_z3"]["mcnemar_active_vs_z3_20"]["p_one_sided"] == 0.0625)
    ck("H3 NOT_SUPPORTED", H["H3_passive_secondary"]["verdict"] == "NOT_SUPPORTED")
    ck("H3 39/48", H["H3_passive_secondary"]["exact"] == 39)
    ck("H4 supported 9/9", H["H4_active_resolves_passive"]["verdict"] == "SUPPORTED"
       and H["H4_active_resolves_passive"]["passive_failures"] == 9
       and H["H4_active_resolves_passive"]["active_recovered"] == 9)
    ck("H5 supported", H["H5_primary_replication"]["verdict"] == "SUPPORTED")
    ck("H6 supported", H["H6_query_efficiency"]["verdict"] == "SUPPORTED"
       and H["H6_query_efficiency"]["max"] <= 8)
    ck("H7 supported", H["H7_checkpoint_resume"]["verdict"] == "SUPPORTED")
    ck("external reviewer blocked", H["H8_external_review"]["verdict"] == "BLOCKED")
    rec = res["reconciliation"]
    ck("E268 reconciliation 48/48", rec["exact"] == 48 and rec["total"] == 48)
    ck("reviewer registry empty", json.loads((B / "E269_REVIEWER_REGISTRY.json").read_text())["status"] == "NOT_OBTAINED")

    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e269.verify.v1", "checks": len(c), "passed": passed,
                      "failed": [x for x in c if not x["ok"]], "counts": counts,
                      "verdict": res["verdict"], "external_review": "NOT_OBTAINED"}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
