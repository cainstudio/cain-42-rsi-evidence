#!/usr/bin/env python3
"""RTR-1 standalone verifier. Recomputes every split, router, cell and hypothesis from the
shipped per-question rows; imports no CAIN code; checks the signed manifest."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"
FAMILIES = ("combo_a", "unseen_b")
TOL = 0.005
MIN_WORK_CUT = 0.10


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def merkle(fs):
    l = sorted(sha(p.read_bytes()) for p in fs)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def split_for(rows, salt):
    stories = sorted({r["story"] for r in rows})
    bit = int.from_bytes(hashlib.sha256(f"{salt}|rtr-split".encode()).digest()[:4], "big") % 2
    dev = {s for i, s in enumerate(stories) if i % 2 == bit}
    return dev, set(stories) - dev


def cell(rows, salt):
    dev, ev = split_for(rows, salt)
    dv = [r for r in rows if r["story"] in dev]
    es = [r for r in rows if r["story"] in ev]

    def eff(rs):
        return float(np.mean([r["full"] - r["base"] for r in rs])) if rs else float("nan")

    def by(rs):
        out = {}
        for r in rs:
            out.setdefault(r["qtype"], []).append(r)
        return out
    dt, et = by(dv), by(es)
    skip = sorted(qt for qt, rs in dt.items() if abs(eff(rs)) < 1e-9)
    sel_base = sorted(qt for qt, rs in dt.items()
                      if float(np.mean([r["base"] for r in rs])) > float(np.mean([r["full"] for r in rs])) + 1e-9)

    def acc(p):
        return float(np.mean([
            r["base"] if p == "BASE" else r["full"] if p == "FULL" else
            (r["base"] if r["qtype"] in skip else r["full"]) if p == "NOOP" else
            (r["base"] if r["qtype"] in sel_base else r["full"]) if p == "QTYPE_SELECT" else
            max(r["base"], r["full"])
            for r in es]))

    def apps(p):
        n = len(es)
        if p in ("BASE", "ORACLE"):
            return 0.0
        if p == "FULL":
            return 1.0
        if p == "NOOP":
            return sum(1 for r in es if r["qtype"] not in skip) / n
        return sum(1 for r in es if r["qtype"] not in sel_base) / n

    pol = {p: {"accuracy": round(acc(p), 6), "applications": round(apps(p), 6)}
           for p in ("BASE", "FULL", "NOOP", "QTYPE_SELECT", "ORACLE")}
    base, full, oracle = pol["BASE"]["accuracy"], pol["FULL"]["accuracy"], pol["ORACLE"]["accuracy"]
    gap = oracle - base
    cap = lambda p: round((pol[p]["accuracy"] - base) / gap, 6) if gap > 1e-12 else 0.0
    table = {}
    for qt, rs in sorted(et.items()):
        e = np.array([r["full"] - r["base"] for r in rs], float)
        b = np.array([r["base"] for r in rs], float)
        n = len(rs)
        se = float(e.std(ddof=1)) / np.sqrt(n) if n > 1 else 0.0
        table[qt] = {"n": n, "base_accuracy": round(float(b.mean()), 6), "effect": round(float(e.mean()), 6),
                     "se": round(se, 6), "mde": round(2.801585 * se, 6),
                     "effect_given_base_wrong": round(float(e[b == 0].mean()), 6) if (b == 0).sum() else None,
                     "effect_given_base_right": round(float(e[b == 1].mean()), 6) if (b == 1).sum() else None}
    return {"policies": pol, "skip": skip, "select_base": sel_base,
            "dev_stories": len(dev), "eval_stories": len(ev),
            "eval_questions": len(es), "dev_questions": len(dv), "qtype_table": table,
            "gap": {"base": base, "full": full, "oracle": oracle, "gap": gap,
                    "captured_full": cap("FULL"), "captured_noop": cap("NOOP"),
                    "captured_qtype_select": cap("QTYPE_SELECT")},
            "salt": salt}


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    ck, fail = [], []

    def check(n, ok, d=""):
        ck.append({"check": n, "ok": bool(ok), "detail": str(d)[:240]})
        if not ok:
            fail.append(n)

    pre = json.loads((root / "RTR_PREREGISTRATION.json").read_text())
    frz = json.loads((root / "RTR_ENGINE_FREEZE.json").read_text())
    rd = json.loads((root / "RTR_ROWS.json").read_text())
    rep = json.loads((root / "RTR_RUN_REPORT.json").read_text())
    rev = json.loads((root / "SALTS.revealed.json").read_text())
    man = json.loads((root / "MANIFEST.json").read_text())
    body = {k: v for k, v in pre.items() if k != "prereg_sha256"}
    check("prereg hash", sha(canon(body)) == pre["prereg_sha256"])
    check("freeze binds prereg", frz["prereg_sha256"] == pre["prereg_sha256"])
    check("report/rows bind prereg", rep["prereg_sha256"] == pre["prereg_sha256"] == rd["prereg_sha256"])
    check("report/rows bind engine", rep["engine_sha256"] == frz["files"] == rd["engine_sha256"] == pre["engine_files"])
    check("sealed", rep.get("sealed") is True and rd.get("sealed") is True)
    salts = rev["salts"]
    check("salt commitment", sha(json.dumps(salts).encode()) == pre["salt_commitment"])
    check("salts used", rd["design"]["salts"] == salts == rep["design"]["salts"])
    if fail:
        print(json.dumps({"checks": len(ck), "passed": sum(x["ok"] for x in ck), "failed": fail}, indent=1))
        return 1
    cells = {}
    for fam in FAMILIES:
        rows = rd["rows"][fam]
        check(f"row count {fam}", len(rows) == 10560)
        check(f"binary outcomes {fam}", all(r["base"] in (0, 1) and r["full"] in (0, 1) for r in rows))
        for salt in salts:
            cells[f"{fam}|{salt}"] = cell(rows, salt)
    mism = []
    for k, v in cells.items():
        if k not in rep["cells"]:
            mism.append(k); continue
        rv = rep["cells"][k]
        if json.dumps(v, sort_keys=True, default=float) != json.dumps(rv, sort_keys=True, default=float):
            mism.append(k)
    check("every cell recomputes (policies, routers, table, gap)", not mism, mism[:4])
    s1, s2 = salts
    hy = {}
    hy["H1_noop_preserves_accuracy"] = all(cells[f"{f}|{s1}"]["policies"]["NOOP"]["accuracy"] >=
                                           cells[f"{f}|{s1}"]["policies"]["FULL"]["accuracy"] - TOL for f in FAMILIES)
    hy["H2_noop_cuts_work"] = all(cells[f"{f}|{s1}"]["policies"]["NOOP"]["applications"] <= 1 - MIN_WORK_CUT for f in FAMILIES)
    hy["H3_no_router_beats_full"] = all(cells[f"{f}|{s1}"]["policies"][p]["accuracy"] <=
                                        cells[f"{f}|{s1}"]["policies"]["FULL"]["accuracy"] + TOL
                                        for f in FAMILIES for p in ("NOOP", "QTYPE_SELECT"))
    hy["H4_replicated_on_salt2"] = all(
        cells[f"{f}|{s2}"]["policies"]["NOOP"]["accuracy"] >= cells[f"{f}|{s2}"]["policies"]["FULL"]["accuracy"] - TOL
        and cells[f"{f}|{s2}"]["policies"]["NOOP"]["applications"] <= 1 - MIN_WORK_CUT
        and cells[f"{f}|{s2}"]["policies"]["QTYPE_SELECT"]["accuracy"] <= cells[f"{f}|{s2}"]["policies"]["FULL"]["accuracy"] + TOL
        for f in FAMILIES)
    hy["H5_skipped_types_are_inert_on_heldout"] = all(
        len(cells[f"{f}|{s1}"]["skip"]) > 0 and all(abs(cells[f"{f}|{s1}"]["qtype_table"][qt]["effect"]) < 1e-3
                                                   for qt in cells[f"{f}|{s1}"]["skip"]) for f in FAMILIES)
    for k, v in hy.items():
        check(k, rep["hypotheses"][k]["supported"] == bool(v), v)
    verdict = "WASTE_REMOVING_ROUTER_SUPPORTED" if all(hy.values()) else "NOT_SUPPORTED"
    check("verdict", rep["verdict"] == verdict == rd["verdict"])
    check("counts", rep["hypotheses_supported"] == sum(hy.values()) and rep["hypotheses_total"] == len(hy))
    check("status", rep["status"] == STATUS == pre["status"])
    check("no model calls", rep.get("model_calls") == 0 and man.get("model_calls") == 0)
    check("external review not claimed", rep.get("external_review") == "NOT_OBTAINED")
    files = sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts
                   and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    mb = {k: man[k] for k in ("schema", "study", "status", "name", "created_at", "verifier", "pubkey_ed25519",
                              "files", "merkle_root", "engine_withheld", "external_review", "model_calls")}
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
