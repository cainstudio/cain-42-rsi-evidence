#!/usr/bin/env python3
"""E320 standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes cell summaries, the five anchor-budget hypotheses, the verdict, the
anchor-rate table, fail-closed counts and the SHA-256 claim chain from raw rows.
"""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = ("world.py", "oracles.py", "enumerate.py", "covers.py", "identify.py", "run.py")
GRAMMARS = ("A", "B")
PANELS = ("honest4", "one_decoy4", "two_decoy4", "two_disjoint4")
ARMS = ("ALWAYS", "POOL05", "DEFER05", "POOL10", "DEFER10", "NONE")
BUDGET = ("POOL05", "DEFER05", "POOL10", "DEFER10", "NONE")
EX = {"E320_MANIFEST.json", "E320_SIGNED_BODY.json", "E320_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E320_OMEGA_SEAL.json",
      "E320_TAMPER_RESULTS.json", "E320_ACCEPTANCE_REGISTRY.json"}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(paths):
    leaves = sorted(sha(p.read_bytes()) for p in paths)
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [sha((leaves[i] + leaves[i + 1]).encode())
                  for i in range(0, len(leaves), 2)]
    return leaves[0] if leaves else sha(b"")


def summary(rows):
    n = len(rows)
    return {
        "n": n,
        "accepted": sum(1 for r in rows if r["accepted"]),
        "accepted_correct": sum(1 for r in rows if r["accepted"] and r["correct"]),
        "false_accept": sum(1 for r in rows if r["false_accept"]),
        "failed": sum(1 for r in rows if r["failed"]),
        "mean_labels": sum(r["labels"] for r in rows) / n,
        "mean_anchor_queries": sum(r["anchor_queries"] for r in rows) / n,
        "anchor_fraction": (sum(r["anchor_queries"] for r in rows) /
                            max(1, sum(r["labels"] for r in rows))),
        "mean_budget_skips": sum(r["budget_skips"] for r in rows) / n,
        "truth_in": sum(1 for r in rows if r["truth_in"]),
    }


def chain(rows):
    prev = "0" * 64
    out = []
    for r in rows:
        h = sha((prev + sha(canon(r))).encode())
        out.append({"i": len(out), "prev": prev, "hash": h})
        prev = h
    return out


def decoy(rows):
    return [r for r in rows if r["panel"] in ("two_decoy4", "two_disjoint4")]


def check(rows):
    d = decoy(rows)
    acc = {a: sum(1 for r in d if r["arm"] == a and r["accepted"] and r["correct"]) for a in ARMS}
    fail = {a: sum(1 for r in d if r["arm"] == a and r["failed"]) for a in ARMS}
    fa = {a: sum(1 for r in d if r["arm"] == a and r["false_accept"]) for a in ARMS}
    return {
        "acc": acc, "fail": fail, "fa": fa,
        "h1": acc["DEFER05"] > acc["POOL05"],
        "h2": acc["DEFER10"] >= acc["POOL10"],
        "h3": acc["DEFER05"] >= 0.9 * acc["ALWAYS"],
        "h6": fa["NONE"] == 0 and fail["NONE"] > fail["ALWAYS"],
    }


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(name, ok, detail=""):
        c.append({"check": name, "ok": bool(ok), "detail": str(detail)[:300]})

    man = json.loads((B / "E320_MANIFEST.json").read_text())
    ck("schema", man.get("schema") == "cain42.e320.manifest.v1")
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

    pre = json.loads((B / "E320_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E320_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E320_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E320_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E320_PREREGISTRATION.json").read_bytes()) ==
       frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("two salts", set(rev["salts"]) == {"primary", "replication"})
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) ==
                               pre["salt_commitment_sha256"][k] for k in rev["salts"]))
    ck("external not faked",
       json.loads((B / "E320_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")

    allr = []
    for salt in ("primary", "replication"):
        st = rep["sets"][salt]
        rows = st["rows"]
        allr += rows
        ck(f"{salt} rows", len(rows) == 384, len(rows))
        ck(f"{salt} unique", len({(r["grammar"], r["panel"], r["arm"], r["world"]) for r in rows}) == 384)
        for g in GRAMMARS:
            for p in PANELS:
                for a in ARMS:
                    k = f"{g}|{p}|{a}"
                    ck(f"{salt} {k}", summary([r for r in rows if r["grammar"] == g and
                                               r["panel"] == p and r["arm"] == a]) == st["summary"][k])
    ck("total claims", len(allr) == 768, len(allr))

    rp = rep["sets"]["primary"]["rows"]
    rr = rep["sets"]["replication"]["rows"]
    cp = check(rp)
    cr = check(rr)
    all_fa = sum(1 for r in allr if r["arm"] in BUDGET and r["false_accept"])
    exp = {
        "H1_defer_beats_pool05": cp["h1"],
        "H2_defer10_ge_pool10": cp["h2"],
        "H3_defer05_near_full": cp["h3"],
        "H4_no_false": all_fa == 0,
        "H5_replication": all((cr["h1"], cr["h2"], cr["h3"])) and
        all(not r["false_accept"] for r in rr if r["arm"] in BUDGET),
        "H6_none_safe_not_live": cp["h6"],
    }
    H = rep["hypotheses"]
    for k, ok in exp.items():
        ck(f"{k} verdict", H[k]["verdict"] == ("SUPPORTED" if ok else "NOT_SUPPORTED"))
    ck("H1 counts", H["H1_defer_beats_pool05"]["defer05"] == cp["acc"]["DEFER05"] and
       H["H1_defer_beats_pool05"]["pool05"] == cp["acc"]["POOL05"])
    ck("H2 counts", H["H2_defer10_ge_pool10"]["defer10"] == cp["acc"]["DEFER10"] and
       H["H2_defer10_ge_pool10"]["pool10"] == cp["acc"]["POOL10"])
    ck("H3 counts", H["H3_defer05_near_full"]["defer05"] == cp["acc"]["DEFER05"] and
       H["H3_defer05_near_full"]["always"] == cp["acc"]["ALWAYS"])
    ck("H4 count", H["H4_no_false"]["false_accepts"] == all_fa)
    ck("H5 acc", H["H5_replication"]["acc"] == cr["acc"])
    ck("H6 counts", H["H6_none_safe_not_live"]["none_failed"] == cp["fail"]["NONE"] and
       H["H6_none_safe_not_live"]["always_failed"] == cp["fail"]["ALWAYS"])
    verdict = ("DEFERRED_ANCHORING_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED")
    ck("verdict", verdict == rep["verdict"] == man.get("label"))
    ck("manifest headline", man.get("headline", {}).get("verdict") == rep["verdict"] and
       man.get("headline", {}).get("claims") == 768)
    for a in ARMS:
        rs = [r for r in allr if r["arm"] == a]
        rate = sum(r["anchor_queries"] for r in rs) / max(1, sum(r["labels"] for r in rs))
        ck(f"anchor rate {a}", abs(rep["anchor_rate"][a] - rate) < 1e-4)
    ck("soundness report", rep["soundness"]["truth_in"] ==
       sum(1 for r in allr if r["arm"] == "ALWAYS" and r["truth_in"]))
    ck("resources counts", rep["resources"]["claims"] == 768 and
       rep["resources"]["decisions"] == 768)

    ch = chain(allr)
    cpj = json.loads((B / "checkpoints/claim_chain.json").read_text())
    ck("chain count", cpj["count"] == 768)
    ck("chain head", cpj["head"] == ch[-1]["hash"])
    ck("chain mid", cpj["mid"] == ch[len(ch) // 2]["hash"])
    ck("chain recompute", sha((ch[-2]["hash"] + sha(canon(allr[-1]))).encode()) == ch[-1]["hash"])
    ck("status line", S in (B / "E320_FINAL_REPORT.md").read_text())
    ck("limits present", len(rep.get("limits", [])) >= 5)
    ck("zero model calls", rep["resources"]["model_calls"] == 0)

    passed = sum(1 for x in c if x["ok"])
    print(json.dumps({"schema": "cain42.e320.verify.v1", "checks": len(c),
                      "passed": passed, "failed": [x for x in c if not x["ok"]],
                      "verdict": verdict}, ensure_ascii=False))
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
