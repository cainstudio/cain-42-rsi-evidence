#!/usr/bin/env python3
"""RSI-ASCENT standalone verifier (record-level; stdlib + cryptography only).

Recomputes every aggregate and hypothesis from the exported campaign rows, checks the governed
memory hash chain, the committed salts, the engine freeze and the signed manifest. The engine is
withheld; this verifies the record, not a re-execution of the simulation.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ARMS = ("FROZEN", "M0", "TWO_X", "M1", "M1_SHUFFLED", "RANDOM", "ORACLE")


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


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def ci(xs):
    m = mean(xs)
    if len(xs) < 2:
        return m, m, m
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    se = sd / math.sqrt(len(xs))
    return m, m - 1.96 * se, m + 1.96 * se


def slope(xs):
    n = len(xs)
    xm = (n - 1) / 2.0
    ym = mean(xs)
    den = sum((i - xm) ** 2 for i in range(n))
    return sum((i - xm) * (x - ym) for i, x in enumerate(xs)) / den if den else 0.0


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ck, fail = [], []

    def check(n, ok, d=""):
        ck.append({"check": n, "ok": bool(ok), "detail": str(d)[:220]})
        if not ok:
            fail.append(n)

    rows = json.loads((root / "RSI_ASCENT_ROWS.json").read_text())
    rep = json.loads((root / "RSI_ASCENT_RUN_REPORT.json").read_text())
    pre = json.loads((root / "RSI_ASCENT_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "RSI_ASCENT_ENGINE_FREEZE.json").read_text())
    salts = json.loads((root / "SALTS.revealed.json").read_text())["salts"]
    man = json.loads((root / "MANIFEST.json").read_text())

    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    check("freeze binds prereg", frz["prereg_sha256"] == pre["prereg_sha256"])
    check("report/rows bind prereg", rep["prereg_sha256"] == rows["prereg_sha256"] == pre["prereg_sha256"])
    eng = pre["engine_files"].get("cain/rsi_ascent/run.py")
    check("report/rows bind engine", rep["engine_sha256"] == rows["engine_sha256"] == eng ==
          frz["files"].get("cain/rsi_ascent/run.py"))
    check("sealed", rep.get("sealed") is True and rows.get("sealed") is True)
    check("salt commitment", sha(json.dumps(salts).encode()) == pre["salt_commitment"])
    check("salt set", list(rows["by_salt"]) == ["salt1", "salt2"])
    if fail:
        print(json.dumps({"checks": len(ck), "passed": sum(x["ok"] for x in ck), "failed": fail}, indent=1))
        return 1

    d = rows["design"]
    check("design constants", d["n_policies"] == 40 and d["n_dev"] == 8 and d["n_campaigns"] == 100
          and d["n_fresh"] == 64 and d["prior_weight"] == 4.0 and list(d["arms"]) == list(ARMS))

    sums = {}
    chain_ok = True
    for idx, (tag, rec) in enumerate(rows["by_salt"].items()):
        rr = rec["rows"]
        check(f"{tag} campaigns", len(rr) == 100)
        check(f"{tag} salt binding", rec.get("salt") == salts[idx])
        sums[tag] = {}
        for a in ARMS:
            sel = [r["selected_true"][a] for r in rr]
            down = [r["downstream"][a] for r in rr]
            m, lo, hi = ci(down)
            sums[tag][a] = {"selected_true_mean": round(mean(sel), 6),
                            "selected_true_last20": round(mean(sel[-20:]), 6),
                            "downstream_mean": round(m, 6), "downstream_ci95": [round(lo, 6), round(hi, 6)],
                            "downstream_last20": round(mean(down[-20:]), 6)}
        sums[tag]["M0_slope"] = round(slope([r["selected_true"]["M0"] for r in rr]), 8)
        sums[tag]["difference"] = {}
        for a in ("M1", "TWO_X", "M1_SHUFFLED", "RANDOM"):
            ds = [r["selected_true"][a] - r["selected_true"]["M0"] for r in rr]
            dd = [r["downstream"][a] - r["downstream"]["M0"] for r in rr]
            ms, ls, hs = ci(ds)
            md, ld, hd = ci(dd)
            sums[tag]["difference"][a] = {"selected_mean": round(ms, 6), "selected_ci95": [round(ls, 6), round(hs, 6)],
                                          "selected_wins": sum(1 for x in ds if x > 0),
                                          "downstream_mean": round(md, 6), "downstream_ci95": [round(ld, 6), round(hd, 6)],
                                          "downstream_wins": sum(1 for x in dd if x > 0)}
        # memory chain
        prev = "0" * 64
        mem = rec["memory"]
        for e in mem.get("chain", []):
            if e.get("prev") != prev:
                chain_ok = False
                break
            bodye = {k: v for k, v in e.items() if k != "hash"}
            if sha(json.dumps(bodye, sort_keys=True, separators=(",", ":")).encode()) != e.get("hash"):
                chain_ok = False
                break
            prev = e["hash"]
        if mem.get("head") != prev or mem.get("entries") != 100:
            chain_ok = False
    check("memory chains", chain_ok)

    mism = []
    for tag in sums:
        for a in ARMS:
            for k in ("selected_true_mean", "selected_true_last20", "downstream_mean", "downstream_last20"):
                if abs(sums[tag][a][k] - rep["summary"][tag][a][k]) > 1e-6:
                    mism.append(f"{tag}/{a}/{k}")
        if abs(sums[tag]["M0_slope"] - rep["summary"][tag]["M0_slope"]) > 1e-8:
            mism.append(f"{tag}/M0_slope")
        for a in ("M1", "TWO_X", "M1_SHUFFLED", "RANDOM"):
            for k in ("selected_mean", "downstream_mean", "selected_wins", "downstream_wins"):
                if abs(sums[tag]["difference"][a][k] - rep["summary"][tag]["difference"][a][k]) > 1e-6:
                    mism.append(f"{tag}/diff/{a}/{k}")
            for k in ("selected_ci95", "downstream_ci95"):
                if any(abs(x - y) > 1e-6 for x, y in zip(sums[tag]["difference"][a][k], rep["summary"][tag]["difference"][a][k])):
                    mism.append(f"{tag}/diff/{a}/{k}")
    check("summary recomputes", not mism, mism[:4])
    check("rungs bind summary", abs(rep["rungs"]["R1_frozen"] - sums["salt1"]["FROZEN"]["selected_true_mean"]) < 1e-6
          and abs(rep["rungs"]["R2_current_selection"] - sums["salt1"]["M0"]["selected_true_mean"]) < 1e-6
          and abs(rep["rungs"]["R3_2x_meta_step"] - sums["salt1"]["TWO_X"]["selected_true_mean"]) < 1e-6
          and abs(rep["rungs"]["R4_governed_memory_selection"] - sums["salt1"]["M1"]["selected_true_mean"]) < 1e-6
          and abs(rep["rungs"]["R5_downstream_gain"] - sums["salt1"]["difference"]["M1"]["downstream_mean"]) < 1e-6)

    H = {}
    H["H1_current_rung_beats_frozen"] = all(
        sums[t]["M0"]["selected_true_mean"] - sums[t]["FROZEN"]["selected_true_mean"] >= 0.05 for t in sums)
    H["H2_third_rung_plateaus"] = all(
        sums[t]["TWO_X"]["selected_true_mean"] - sums[t]["M0"]["selected_true_mean"] < 0.010
        and abs(sums[t]["M0_slope"]) < 0.0002 for t in sums)
    H["H3_memory_improves_the_process"] = all(
        sums[t]["difference"]["M1"]["selected_mean"] >= 0.012
        and sums[t]["difference"]["M1"]["selected_ci95"][0] > 0 for t in sums)
    H["H4_improved_process_produces_better_improvements"] = all(
        sums[t]["difference"]["M1"]["downstream_mean"] >= 0.015
        and sums[t]["difference"]["M1"]["downstream_ci95"][0] > 0 for t in sums)
    H["H5_final_rung_retention"] = all(
        sums[t]["M1"]["selected_true_last20"] / sums[t]["ORACLE"]["selected_true_last20"] >= 0.98
        and sums[t]["M0"]["selected_true_last20"] / sums[t]["ORACLE"]["selected_true_last20"] < 0.98 for t in sums)
    H["H6_history_is_the_cause"] = all(
        sums[t]["difference"]["M1_SHUFFLED"]["selected_mean"] < 0.005
        and sums[t]["M1"]["selected_true_mean"] - sums[t]["TWO_X"]["selected_true_mean"] >= 0.010 for t in sums)
    H["H7_replication"] = all(H[k] for k in H)
    for k, v in H.items():
        check(k, rep["hypotheses"][k]["supported"] == v, v)
    want = "RSI_FIFTH_RUNG_SUPPORTED" if all(H.values()) else "NOT_SUPPORTED"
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
