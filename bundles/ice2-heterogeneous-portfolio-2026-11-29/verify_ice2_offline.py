#!/usr/bin/env python3
"""ICE-2 auditor.

Re-executes every sealed row with the study's deterministic solver and recomputes every hypothesis.
It also recomputes the reference verdict independently on a committed sample of two instances per
family per salt. It does NOT independently re-implement DPLL/WalkSAT; that is disclosed.

    python3 verify_ice2_offline.py [BUNDLE_DIR]
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
TENANT = "cain42-ice"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(vals):
    l = sorted(vals)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else __file__).resolve()
    if d.is_file():
        d = d.parent
    sys.path.insert(0, str(d))
    sys.path.insert(0, str(Path.cwd()))
    from cain.intelligence_compounding import portfolio as P

    checks, bad = [], []

    def check(name, ok, detail=""):
        checks.append({"check": name, "passed": bool(ok), "detail": detail})
        if not ok:
            bad.append(name)

    man = json.loads((d / "MANIFEST.json").read_text())
    files = {f["path"]: f["sha256"] for f in man["files"]}
    actual = {k: sha((d / k).read_bytes()) for k in files if (d / k).exists()}
    check("01_hashes", all(actual.get(k) == v for k, v in files.items()), f"{len(actual)}/{len(files)}")
    check("02_merkle", merkle(list(actual.values())) == man["merkle_root"], man["merkle_root"][:16])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
            bytes.fromhex(man["signature"]),
            canon({k: man[k] for k in ("schema", "bundle", "files", "merkle_root", "status_line")}))
        check("03_signature", True)
    except Exception as e:
        check("03_signature", False, str(e))

    rep = json.loads((d / "ICE2_RUN_REPORT.json").read_text())
    pre = json.loads((d / "ICE2_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "ICE2_SALTS_REVEALED.json").read_text())
    check("04_prereg", rep.get("prereg_sha256") == sha((d / "ICE2_PREREGISTRATION.json").read_bytes()))
    check("05_salts", all(sha(salts[k].encode()) == pre["salt_commitments"][k] for k in salts))
    check("06_status", rep["status"] == STATUS)

    fam_by_id = {f["id"]: f for f in P.FAMILIES}
    mismatch, solved_check = [], {}
    for sid, salt in salts.items():
        for fid, famout in rep["results"][sid]["families"].items():
            fam = fam_by_id[fid]
            for arm, ax in famout["arms"].items():
                cap = ax["cap"]
                correct = 0
                for row in ax["sealed"]["rows"]:
                    cl, n = P.instance(salt, fam, row["tag"])
                    seed = int(hashlib.sha256((salt + cap + row["tag"]).encode()).hexdigest()[:8], 16)
                    st, work, a = P.solve_cap(cap, cl, n, seed)
                    ok = st == row["status"]
                    if st == "SAT":
                        ok = ok and P.witness_ok(cl, a)
                    if not ok:
                        mismatch.append(f"{sid}:{fid}:{arm}:{row['tag']}:{st}!={row['status']}")
                    if row["correct"] and ok:
                        correct += 1
                solved_check[f"{sid}:{fid}:{arm}"] = correct
    check("07_rows_reexecuted", not mismatch, f"{len(mismatch)} mismatches")
    ok_counts = all(solved_check[f"{sid}:{fid}:{arm}"] == famout["arms"][arm]["sealed"]["solved"]
                    for sid in salts for fid, famout in rep["results"][sid]["families"].items()
                    for arm in famout["arms"])
    check("08_counts", ok_counts)

    # independent reference recomputation on a committed 2-per-family sample
    sample = {}
    ref_bad = []
    for sid, salt in salts.items():
        for fid, famout in rep["results"][sid]["families"].items():
            fam = fam_by_id[fid]
            for row in famout["arms"]["LEARNED"]["sealed"]["rows"][:2]:
                cl, n = P.instance(salt, fam, row["tag"])
                seed = int(hashlib.sha256((salt + row["tag"]).encode()).hexdigest()[:8], 16)
                ref = P.reference(cl, n, seed)
                sample[f"{sid}:{fid}:{row['tag']}"] = {"report": row["reference"], "recomputed": ref}
                if ref != row["reference"]:
                    ref_bad.append(f"{sid}:{fid}:{row['tag']}")
    (d / "ICE2_REFERENCE_SAMPLE.json").write_text(json.dumps(sample, indent=1))
    check("09_reference_sample", not ref_bad, f"{len(sample)} sampled, {len(ref_bad)} disagree")

    def tot(sid, arm):
        return sum(r["arms"][arm]["sealed"]["solved"] for r in rep["results"][sid]["families"].values())

    def rows(sid, arm):
        out = {}
        for fid, r in rep["results"][sid]["families"].items():
            for row in r["arms"][arm]["sealed"]["rows"]:
                out[f"{fid}:{row['tag']}"] = row["correct"]
        return out

    def pval(a, b, cap):
        bo = co = 0
        for sid in salts:
            ra, rb = rows(sid, a), rows(sid, b)
            for t in ra:
                if ra[t] and not rb.get(t):
                    bo += 1
                elif rb.get(t) and not ra[t]:
                    co += 1
        return bo, co, P.mcnemar(bo, co)

    for key, a, b in (("H1_router_beats_dpll", "LEARNED", "FIXED_DPLL"),
                      ("H2_router_beats_walksat", "LEARNED", "FIXED_WALKSAT")):
        bo, co, p = pval(a, b, key)
        ok = sum(tot(s, a) for s in salts) > sum(tot(s, b) for s in salts) and p < 0.05
        check("10_" + key, (rep["hypotheses"][key]["verdict"] == "SUPPORTED") == ok,
              f"{bo}/{co} p={p:.6f}")
    near = all(tot(s, "LEARNED") >= tot(s, "ORACLE") - 2 for s in salts)
    check("11_H3", (rep["hypotheses"]["H3_router_near_oracle"]["verdict"] == "SUPPORTED") == near)
    reg = all(tot(s, "LEARNED") >= tot(s, "FIXED_DPLL") for s in salts)
    check("12_H4", (rep["hypotheses"]["H4_regression"]["verdict"] == "PASS") == reg)

    exp = json.loads((d / "ICE2_MEMORY_EXPORT.json").read_text())
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        for sid, store in exp["stores"].items():
            pub = {a: bytes.fromhex(h) for a, h in store["pubs"].items()}
            prev, ok = "", True
            for e in store["entries"]:
                body = canon({k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev",
                                                "nonce", "created_at", "grants_authority", "executable")})
                ok = e["prev"] == prev and e["tenant"] == TENANT
                ok = ok and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
                if ok:
                    try:
                        Ed25519PublicKey.from_public_bytes(pub[e["agent"]]).verify(bytes.fromhex(e["sig"]), body)
                    except Exception:
                        ok = False
                if not ok:
                    break
                prev = e["hash"]
            check(f"13_memory:{sid}", ok and len(store["entries"]) > 0, f"{len(store['entries'])} entries")
    except Exception as e:
        check("13_memory", False, str(e))
    check("14_no_model_calls", rep.get("model_calls", 0) == 0)

    out = {"schema": "cain42.ice2.audit.v1", "checks": checks,
           "passed": sum(c["passed"] for c in checks), "total": len(checks),
           "ok": all(c["passed"] for c in checks)}
    print(json.dumps(out, indent=1))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
