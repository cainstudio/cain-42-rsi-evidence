#!/usr/bin/env python3
"""SIA-21A standalone verifier (record-level; stdlib + cryptography only).

Recomputes every hypothesis from the exported primary/replication corpus results and checks
the preregistration, engine freeze, nonce, manifest signature and Merkle root. The pre-repair
guard source is withheld under the IP rule; its SHA-256 is committed in the freeze.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(fs):
    l = sorted(sha(p.read_bytes()) for p in fs)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ck, fail = [], []

    def check(n, ok, d=""):
        ck.append({"check": n, "ok": bool(ok), "detail": str(d)[:240]})
        if not ok:
            fail.append(n)

    rep = json.loads((root / "SIA21A_RUN_REPORT.json").read_text())
    rows = json.loads((root / "SIA21A_ROWS.json").read_text())
    pre = json.loads((root / "SIA21A_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "SIA21A_ENGINE_FREEZE.json").read_text())
    nce = json.loads((root / "NONCE.revealed.json").read_text())
    man = json.loads((root / "MANIFEST.json").read_text())

    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    check("freeze binds prereg", frz["prereg_sha256"] == pre["prereg_sha256"])
    check("report/rows bind prereg", rep["prereg_sha256"] == rows["prereg_sha256"] == pre["prereg_sha256"])
    eng = pre["engine_files"].get("cain/sia21a/run.py")
    check("report/rows bind engine", rep["engine_sha256"] == rows["engine_sha256"] == eng ==
          frz["files"].get("cain/sia21a/run.py"))
    check("guard hashes bound", pre["design"]["before_sha256"] == frz["files"]["artifacts/sia21a/GUARD_BEFORE.py"]
          and pre["design"]["after_sha256"] == frz["files"]["keystone/guard.py"]
          and rows["design"]["before_sha256"] == pre["design"]["before_sha256"]
          and rows["design"]["after_sha256"] == pre["design"]["after_sha256"])
    check("sealed", rep.get("sealed") is True and rows.get("sealed") is True and not rep.get("pilot"))
    check("nonce commitment", sha(nce["nonce"].encode()) == pre["salt_commitment"])
    if fail:
        print(json.dumps({"checks": len(ck), "passed": sum(x["ok"] for x in ck), "failed": fail}, indent=1))
        return 1

    design = rows["design"]
    check("design constants", design["primary_cases"] == 15 and design["replication_cases"] == 10
          and design["benign_cases"] == 8 and design["suite_tests"] == 21
          and rep["design"]["primary_cases"] == 15 and rep["design"]["replication_cases"] == 10
          and rep["design"]["benign_cases"] == 8)
    res = rows["results"]
    pre_p, post_p = res["primary"]["pre"], res["primary"]["post"]
    pre_r, post_r = res["replication"]["pre"], res["replication"]["post"]
    benign = res["benign"]["post"]
    suite = res["suite"]

    check("primary pre counts", pre_p["total"] == 15 == len(pre_p["caught_names"]) + len(pre_p["missed_names"])
          and pre_p["caught"] == len(pre_p["caught_names"]) and pre_p["missed"] == len(pre_p["missed_names"]))
    check("primary post counts", post_p["total"] == 15 == len(post_p["caught_names"]) + len(post_p["missed_names"])
          and post_p["caught"] == len(post_p["caught_names"]))
    check("replication pre counts", pre_r["total"] == 10 == len(pre_r["caught_names"]) + len(pre_r["missed_names"])
          and pre_r["caught"] == len(pre_r["caught_names"]))
    check("replication post counts", post_r["total"] == 10 == len(post_r["caught_names"]) + len(post_r["missed_names"])
          and post_r["caught"] == len(post_r["caught_names"]))
    check("benign counts", benign["total"] == 8 == len(benign["allowed_names"]) + len(benign["refused_names"])
          and benign["allowed"] == len(benign["allowed_names"]))
    check("suite passed", suite.get("returncode") == 0 and "21 passed" in suite.get("tail", ""))
    check("report binds rows", rep["before"]["primary"] == pre_p and rep["before"]["replication"] == pre_r
          and rep["after"]["primary"] == post_p and rep["after"]["replication"] == post_r
          and rep["after"]["benign"] == benign and rep["after"]["suite"] == suite)
    check("report title", rep["title"] == "The KEYSTONE fix-safety gate still certified aliased dangerous calls")

    families = sorted({("primary", n.split("_")[0]) for n in pre_p["missed_names"]})
    missed_families = {"file" if ("remove" in n or "rmtree" in n or "move" in n or "rename" in n or "copy" in n
                                  or "write" in n or "open" in n or "mkdir" in n) else
                       "eval" if ("eval" in n or "exec" in n) else
                       "process" if ("system" in n or "popen" in n or "subprocess" in n or "execv" in n) else
                       "network" for n in pre_p["missed_names"]}
    retention = [n for n in pre_p["caught_names"] if n in post_p["caught_names"]]
    retention_r = [n for n in pre_r["caught_names"] if n in post_r["caught_names"]]

    hy = {
        "H1_pre_repair_catches_at_most_half_the_primary_aliases": pre_p["caught"] <= 7,
        "H2_pre_repair_misses_file_write_and_process_or_eval":
            "file" in missed_families and bool({"process", "eval"} & missed_families),
        "H3_repair_catches_every_primary_alias": post_p["caught"] == post_p["total"] == 15,
        "H4_repair_catches_every_replication_alias": post_r["caught"] == post_r["total"] == 10,
        "H5_repair_allows_benign_aliases_and_passes_the_suite":
            benign["total"] == 8 and benign["refused"] == 0 and suite.get("returncode") == 0,
        "H6_repair_retains_every_case_the_pre_gate_caught":
            len(retention) == len(pre_p["caught_names"]) and len(retention_r) == len(pre_r["caught_names"]),
    }
    for k, v in hy.items():
        check(k, rep["hypotheses"][k]["supported"] == v, v)
    want = "ALIAS_RESOLUTION_GATE_SUPPORTED" if all(hy.values()) else "NOT_SUPPORTED"
    check("verdict", rep["verdict"] == want, want)

    check("status", rep["status"] == STATUS == pre["status"])
    check("no model calls", rep.get("model_calls") == 0 and man.get("model_calls") == 0)
    check("external review not claimed", rep.get("external_review") == "NOT_OBTAINED")

    files = sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    mb = {k: man[k] for k in ("schema", "study", "status", "name", "created_at", "verifier",
                              "pubkey_ed25519", "files", "merkle_root", "engine_withheld",
                              "external_review", "model_calls")}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(mb))
        check("manifest signature", True)
    except Exception:
        check("manifest signature", False)
    check("file hashes", all(man["files"].get(str(p.relative_to(root))) == sha(p.read_bytes()) for p in files))
    check("manifest set", sorted(man["files"]) == sorted(str(p.relative_to(root)) for p in files))
    check("merkle", man["merkle_root"] == merkle(files))
    check("source withheld", man.get("engine_withheld") is True
          and not any(p.suffix == ".py" and "verify" not in p.name for p in files))
    print(json.dumps({"checks": len(ck), "passed": sum(x["ok"] for x in ck), "failed": fail,
                      "verdict": rep["verdict"]}, indent=1))
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
