#!/usr/bin/env python3
"""E331 standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Recomputes every hypothesis and the verdict from the raw run rows, checks the salt
commitments, the SHA-256 trace chain, the manifest signature and the Merkle root, and
checks the soundness invariants of the reported recovery (conflict rows are never
reported before the drift; a monitored or suffix-recovered final claim is never wrong).
"""
import hashlib
import json
import sys
from pathlib import Path

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENG = ("drift.py", "learner.py", "run.py")
EX = {"E331_MANIFEST.json", "E331_SIGNED_BODY.json", "E331_VERIFICATION_RESULTS.json",
      "MANIFEST.json", "MERKLE_ROOT.txt", "PUBLICATION.json", "E331_OMEGA_SEAL.json",
      "E331_TAMPER_RESULTS.json", "E331_ACCEPTANCE_REGISTRY.json"}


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


def chain(rows):
    prev = "0" * 64
    out = []
    for r in rows:
        h = sha((prev + sha(canon(r))).encode())
        out.append({"i": len(out), "prev": prev, "hash": h})
        prev = h
    return out


def frac(rows, pred):
    return sum(1 for r in rows if pred(r)) / len(rows) if rows else 0.0


def main():
    B = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    c = []

    def ck(n, ok, d=""):
        c.append({"check": n, "ok": bool(ok), "detail": str(d)[:300]})

    man = json.loads((B / "E331_MANIFEST.json").read_text())
    ck("schema", man.get("schema") == "cain42.e331.manifest.v1")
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

    pre = json.loads((B / "E331_PREREGISTRATION.json").read_text())
    frz = json.loads((B / "E331_PREREGISTRATION_FREEZE.json").read_text())
    rep = json.loads((B / "E331_RUN_REPORT.json").read_text())
    rev = json.loads((B / "E331_SALT_REVEALED.json").read_text())
    ck("prereg hash", sha((B / "E331_PREREGISTRATION.json").read_bytes()) ==
       frz["preregistration_sha256"])
    ck("freeze before run", frz["frozen_at"] <= rep["generated_at"])
    ck("salt commitments", all(sha(bytes.fromhex(rev["salts"][k])) ==
                               pre["salt_commitment_sha256"][k] for k in rev["salts"]))
    ck("external not faked",
       json.loads((B / "E331_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status") == "NOT_OBTAINED")
    ck("engine hashes", len(pre.get("engine_sha256", {})) == len(ENG))
    ck("pinned dependency", len(pre.get("dependency_sha256", {})) == 2)

    allr = []
    for salt in ("primary", "replication"):
        rows = rep["sets"][salt]["rows"]
        allr += rows
        ck(f"{salt} rows", len(rows) == 320, len(rows))
        ck(f"{salt} unique", len({(r["grammar"], r["world"], r["cell"], r["arm"])
                                  for r in rows}) == 320)
    ck("total runs", len(allr) == 640, len(allr))
    drift = [r for r in allr if r["cell"] != "static"]
    static = [r for r in allr if r["cell"] == "static"]
    mid = [r for r in drift if r["cell"].startswith("mid")]
    ck("drift/static split", len(drift) == 512 and len(static) == 128)
    ck("drift admitted", all(r["diff_rate"] >= 0.05 - 1e-9 for r in drift))
    ck("static no drift", all(r["diff_rate"] == 0 for r in static))

    stale_mid = [r for r in mid if r["arm"] == "STALE"]
    h1 = frac(stale_mid, lambda r: r["false_accept"]) >= 0.10
    mon = [r for r in drift if r["arm"] == "MONITOR"]
    mon_det = frac(mon, lambda r: r["detected"])
    mon_wrong = sum(1 for r in mon if r["false_accept"])
    h2 = mon_det >= 0.90 and mon_wrong == 0
    suf = [r for r in drift if r["arm"] == "SUFFIX"]
    suf_rec = frac(suf, lambda r: r["final_correct"])
    suf_wrong = sum(1 for r in suf if r["false_accept"])
    h3 = suf_rec >= 0.75 and suf_wrong == 0
    key = lambda r: (r["grammar"], r["world"], r["cell"])
    rest = {key(r): r for r in drift if r["arm"] == "RESTART"}
    pairs = [(r, rest[key(r)]) for r in suf if key(r) in rest
             and r["final_correct"] and rest[key(r)]["final_correct"]]
    win = sum(1 for a, b in pairs if a["post_drift_learning"] < b["post_drift_learning"])
    h4 = (win / len(pairs) if pairs else 0.0) >= 0.60
    h5 = (sum(1 for r in static if r["detected"]) == 0 and
          frac(static, lambda r: r["final_correct"]) == 1.0)
    rep_rows = rep["sets"]["replication"]["rows"]
    rd = [r for r in rep_rows if r["cell"] != "static"]
    rmon = [r for r in rd if r["arm"] == "MONITOR"]
    rsuf = [r for r in rd if r["arm"] == "SUFFIX"]
    h6 = (frac(rmon, lambda r: r["detected"]) >= 0.90 and
          sum(1 for r in rmon if r["false_accept"]) == 0 and
          frac(rsuf, lambda r: r["final_correct"]) >= 0.75 and
          sum(1 for r in rsuf if r["false_accept"]) == 0)
    H = rep["hypotheses"]
    for k, ok in (("H1_mid_stale_wrong", h1), ("H2_monitor_safe", h2),
                  ("H3_suffix_recovers", h3), ("H4_suffix_cheaper", h4),
                  ("H5_static_control", h5), ("H6_replication", h6)):
        ck(f"{k} verdict", H[k]["verdict"] == ("SUPPORTED" if ok else "NOT_SUPPORTED"),
           H[k]["verdict"])
    ck("H1 fraction", abs(H["H1_mid_stale_wrong"]["fraction"] -
                          frac(stale_mid, lambda r: r["false_accept"])) < 0.0002)
    ck("H2 detected fraction", abs(H["H2_monitor_safe"]["detected_fraction"] - mon_det) < 0.0002)
    ck("H3 recovered fraction", abs(H["H3_suffix_recovers"]["recovered_fraction"] - suf_rec) < 0.0002)
    ck("H4 win fraction", abs(H["H4_suffix_cheaper"]["win_fraction"] -
                              (win / len(pairs) if pairs else 0.0)) < 0.0002)
    verdict = ("DRIFT_FAIL_CLOSED_RECOVERY_SUPPORTED"
               if all((h2, h3, h4, h5, h6)) else "NOT_SUPPORTED")
    ck("verdict", verdict == rep["verdict"] == man.get("label"))
    f = rep["finding"]
    ck("finding fractions",
       abs(f["stale_mid_wrong"] - frac(stale_mid, lambda r: r["false_accept"])) < 0.0002 and
       abs(f["monitor_detected"] - mon_det) < 0.0002 and
       abs(f["suffix_recovered"] - suf_rec) < 0.0002 and
       abs(f["suffix_cheaper_fraction"] - (win / len(pairs) if pairs else 0.0)) < 0.0002)
    ck("finding counts", f["monitor_wrong_final"] == mon_wrong == 0 and
       f["suffix_wrong_final"] == suf_wrong == 0 and
       f["monitor_transient_wrong"] == sum(1 for r in mon if r["transient_wrong"]))
    ck("manifest headline", man.get("headline", {}).get("verdict") == verdict and
       man.get("headline", {}).get("runs") == 640 and
       man.get("headline", {}).get("monitor_transient_wrong") ==
       sum(1 for r in mon if r["transient_wrong"]))

    # soundness invariants of the report itself
    bad = [r for r in suf if r["conflict_upper_bound_error"] is not None and
           r["conflict_upper_bound_error"] < 0]
    ck("conflict index is never before the drift", not bad, bad[:3])
    ck("monitor never keeps a wrong rule",
       not [r for r in mon if r["detected"] and r["false_accept"]])
    ck("suffix never keeps a wrong rule", not [r for r in suf if r["false_accept"]])
    ck("stale sees no drift", not [r for r in drift if r["arm"] == "STALE" and r["detected"]])

    ch = chain(allr)
    cp = json.loads((B / "checkpoints/claim_chain.json").read_text())
    ck("chain count", cp["count"] == 640, cp["count"])
    ck("chain head", cp["head"] == ch[-1]["hash"])
    ck("chain mid", cp["mid"] == ch[len(ch) // 2]["hash"])
    ck("chain recompute", sha((ch[-2]["hash"] + sha(canon(allr[-1]))).encode()) == ch[-1]["hash"])
    ck("status line", S in (B / "E331_FINAL_REPORT.md").read_text())
    ck("limits present", len(rep.get("limits", [])) >= 6)
    ck("zero model calls", rep["resources"]["model_calls"] == 0 and
       rep["resources"]["api_spend_usd"] == 0.0)

    passed = sum(1 for x in c if x["ok"])
    out = {"schema": "cain42.e331.verify.v1", "checks": len(c), "passed": passed,
           "failed": [x for x in c if not x["ok"]], "verdict": verdict,
           "monitor_detected": round(mon_det, 4), "monitor_transient_wrong":
           sum(1 for r in mon if r["transient_wrong"]),
           "suffix_recovered": round(suf_rec, 4), "suffix_cheaper":
           round(win / len(pairs), 4) if pairs else 0.0}
    print(json.dumps(out))
    try:
        (B.parent / "E331_VERIFICATION_RESULTS.json").write_text(json.dumps(
            {"returncode": 0 if passed == len(c) else 1, "checks": len(c),
             "passed": passed, "output": json.dumps(out)}, indent=1))
    except OSError:
        pass
    return 0 if passed == len(c) else 1


if __name__ == "__main__":
    sys.exit(main())
