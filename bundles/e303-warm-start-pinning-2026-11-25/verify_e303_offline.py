#!/usr/bin/env python3
"""E303 standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes every headline number from raw claim rows: cell summaries, hypotheses,
verdict, warm/cold comparisons, fail-closed counts, truth-in-set and the SHA-256 claim
chain. Verifies the preregistration hash, salt commitments, manifest signature, every
file digest and the Merkle root.
"""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = ("world.py", "oracles.py", "enumerate.py", "covers.py", "identify.py", "run.py")
GRAMMARS = ("A", "B")
PANELS = ("honest4", "one_decoy4", "two_decoy4", "two_disjoint4")
ARMS = ("COLD", "WARM", "WARM3")
EX = {"E303_MANIFEST.json", "E303_SIGNED_BODY.json", "E303_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E303_OMEGA_SEAL.json",
      "E303_TAMPER_RESULTS.json", "E303_ACCEPTANCE_REGISTRY.json"}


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
        leaves = [sha((leaves[i] + leaves[i + 1]).encode())
                  for i in range(0, len(leaves), 2)]
    return leaves[0]


def summary(rows):
    n = len(rows)
    return {
        "n": n,
        "accepted": sum(1 for r in rows if r["accepted"]),
        "accepted_correct": sum(1 for r in rows if r["accepted"] and r["correct"]),
        "false_accept": sum(1 for r in rows if r["false_accept"]),
        "correct": sum(1 for r in rows if r["correct"]),
        "failed": sum(1 for r in rows if r["failed"]),
        "cap_or_empty": sum(1 for r in rows if r["failed"] == "cap_or_empty"),
        "budget": sum(1 for r in rows if r["failed"] == "budget"),
        "truth_in": sum(1 for r in rows if r["truth_in"]),
        "mean_labels": sum(r["labels"] for r in rows) / n,
        "mean_anchor_queries": sum(r["anchor_queries"] for r in rows) / n,
        "mean_warm_labels": sum(r["warm_labels"] for r in rows) / n,
        "anchor_fraction": (sum(r["anchor_queries"] for r in rows) /
                            max(1, sum(r["labels"] for r in rows))),
    }


def chain(rows):
    prev = "0" * 64
    out = []
    for r in rows:
        h = sha((prev + sha(canon(r))).encode())
        out.append({"i": len(out), "prev": prev, "hash": h})
        prev = h
    return out


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(name, ok, detail=""):
        c.append({"check": name, "ok": bool(ok), "detail": str(detail)[:300]})

    man = json.loads((B / "E303_MANIFEST.json").read_text())
    ck("schema", man.get("schema") == "cain42.e303.manifest.v1")
    ck("status", man.get("status") == S)
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(body))
        ck("signature", True)
    except Exception as ex:
        ck("signature", False, ex)
    files = man.get("files", {})
    ck("files present", all((B / k).exists() for k in files))
    ck("file hashes", not [k for k, h in files.items()
                           if (B / k).exists() and sha((B / k).read_bytes()) != h])
    ck("merkle", merkle(sorted(B / k for k in files if (B / k).exists())) == man.get("merkle_root"))
    present = {str(x.relative_to(B)) for x in B.rglob("*")
               if x.is_file() and "__pycache__" not in x.parts}
    ck("no unlisted file", not (present - set(files) - EX), sorted(present - set(files) - EX)[:5])
    ck("source withheld", not any((B / n).exists() for n in ENG))

    pre = json.loads((B / "E303_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E303_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E303_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E303_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E303_PREREGISTRATION.json").read_bytes()) ==
       frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("two salts", set(rev["salts"]) == {"primary", "replication"})
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) ==
                               pre["salt_commitment_sha256"][k] for k in rev["salts"]))
    ck("external not faked",
       json.loads((B / "E303_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")

    allr = []
    for salt in ("primary", "replication"):
        st = rep["sets"][salt]
        rows = st["rows"]
        allr += rows
        ck(f"{salt} rows", len(rows) == 192, len(rows))
        ck(f"{salt} unique", len({(r["grammar"], r["panel"], r["arm"], r["world"]) for r in rows}) == 192)
        for g in GRAMMARS:
            for p in PANELS:
                for a in ARMS:
                    k = f"{g}|{p}|{a}"
                    ck(f"{salt} {k}", summary([r for r in rows if r["grammar"] == g and
                                               r["panel"] == p and r["arm"] == a]) == st["summary"][k])
    ck("total claims", len(allr) == 384, len(allr))

    warm = [r for r in allr if r["arm"] == "WARM"]
    cold = [r for r in allr if r["arm"] == "COLD"]
    rp = rep["sets"]["primary"]["rows"]
    rr = rep["sets"]["replication"]["rows"]
    w3d = [r for r in rp if r["arm"] == "WARM3" and r["panel"] in ("two_decoy4", "two_disjoint4")]
    acc = sum(1 for r in warm if r["accepted"] and r["correct"])
    h1 = sum(1 for r in warm if r["false_accept"]) == 0
    h2 = acc >= 0.95 * len(warm)
    h3 = all(not r["failed"] for r in allr if r["arm"] == "WARM" and r["grammar"] == "B")
    h4 = all(
        sum(1 for r in rep["sets"][s]["rows"] if r["arm"] == "WARM" and r["accepted"] and r["correct"]) >=
        sum(1 for r in rep["sets"][s]["rows"] if r["arm"] == "COLD" and r["accepted"] and r["correct"]) + 10 and
        sum(1 for r in rep["sets"][s]["rows"] if r["arm"] == "WARM" and r["failed"]) <
        sum(1 for r in rep["sets"][s]["rows"] if r["arm"] == "COLD" and r["failed"])
        for s in ("primary", "replication"))
    h5 = sum(1 for r in w3d if r["false_accept"]) >= 1
    mean_warm = sum(r["labels"] for r in warm) / len(warm)
    h6 = mean_warm <= 70
    rwarm = [r for r in rr if r["arm"] == "WARM"]
    h7 = (sum(1 for r in rwarm if r["false_accept"]) == 0 and
          sum(1 for r in rwarm if r["accepted"] and r["correct"]) >= 0.95 * len(rwarm) and
          all(not r["failed"] for r in rr if r["arm"] == "WARM" and r["grammar"] == "B"))
    exp = {"H1_warm_no_false": h1, "H2_warm_liveness": h2, "H3_warm_cap_free_b": h3,
           "H4_warm_recovers_cold_losses": h4, "H5_warm3_captured": h5,
           "H6_warm_label_cost": h6, "H7_replication": h7}
    H = rep["hypotheses"]
    for k, ok in exp.items():
        ck(f"{k} verdict", H[k]["verdict"] == ("SUPPORTED" if ok else "NOT_SUPPORTED"))
    ck("H1 count", H["H1_warm_no_false"]["false_accepts"] ==
       sum(1 for r in warm if r["false_accept"]))
    ck("H2 count", H["H2_warm_liveness"]["accepted_correct"] == acc)
    ck("H3 count", H["H3_warm_cap_free_b"]["cap_failures"] ==
       sum(1 for r in allr if r["arm"] == "WARM" and r["grammar"] == "B" and r["failed"]))
    ck("H4 counts", H["H4_warm_recovers_cold_losses"]["warm_acc"] == acc and
       H["H4_warm_recovers_cold_losses"]["cold_acc"] ==
       sum(1 for r in cold if r["accepted"] and r["correct"]))
    ck("H5 count", H["H5_warm3_captured"]["warm3_false_accepts_decoy_primary"] ==
       sum(1 for r in w3d if r["false_accept"]))
    ck("H6 labels", abs(H["H6_warm_label_cost"]["mean_labels"] - mean_warm) < 0.005)
    ck("soundness report", rep["soundness"]["truth_in"] ==
       sum(1 for r in warm if r["truth_in"]) and rep["soundness"]["warm_claims"] == len(warm))
    ck("resources counts", rep["resources"]["claims"] == 384 and
       rep["resources"]["decisions"] == 384)
    verdict = ("WARM_START_PINNING_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED")
    ck("verdict", verdict == rep["verdict"] == man.get("label"))
    ck("manifest headline", man.get("headline", {}).get("verdict") == rep["verdict"] and
       man.get("headline", {}).get("claims") == 384)

    ch = chain(allr)
    cp = json.loads((B / "checkpoints/claim_chain.json").read_text())
    ck("chain count", cp["count"] == 384)
    ck("chain head", cp["head"] == ch[-1]["hash"])
    ck("chain mid", cp["mid"] == ch[len(ch) // 2]["hash"])
    ck("chain recompute", sha((ch[-2]["hash"] + sha(canon(allr[-1]))).encode()) == ch[-1]["hash"])
    ck("status line", S in (B / "E303_FINAL_REPORT.md").read_text())
    ck("limits present", len(rep.get("limits", [])) >= 5)
    ck("zero model calls", rep["resources"]["model_calls"] == 0)

    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e303.verify.v1", "checks": len(c),
                      "passed": passed, "failed": [x for x in c if not x["ok"]],
                      "verdict": verdict}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
