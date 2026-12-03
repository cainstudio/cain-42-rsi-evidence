#!/usr/bin/env python3
"""E403-M standalone auditor. Imports no CAIN code.

Recomputes the shared-memory chain and signatures, every admitted macro's behavior, every sealed
solution's program, the primitives-only baseline, and every hypothesis/verdict from the raw rows.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

MOD = 1009
XS = [0, 1, 2, 3, 4, 5]
PRIMS = [
    ("add1", lambda x: (x + 1) % MOD),
    ("add7", lambda x: (x + 7) % MOD),
    ("mul2", lambda x: (x * 2) % MOD),
    ("square", lambda x: (x * x) % MOD),
    ("cube1", lambda x: (x * x * x + 1) % MOD),
    ("neg", lambda x: (-x) % MOD),
]
F = [f for _, f in PRIMS]
TENANT = "cain42-e403m"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def beh(ops):
    b = list(XS)
    for i in ops:
        b = [F[i](x) for x in b]
    return tuple(b)


def apply(prog, lib):
    b = list(XS)
    for s in prog:
        ops = [s] if isinstance(s, int) else lib[s]["ops"]
        for i in ops:
            b = [F[i](x) for x in b]
    return tuple(b)


def prim_baseline(target):
    def rec(prog):
        if len(prog) > 0 and beh(prog) == target:
            return prog
        if len(prog) == 3:
            return None
        for i in range(6):
            r = rec(prog + [i])
            if r is not None:
                return r
        return None
    return rec([])


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    rep = json.loads((d / "E403M_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    checks = []

    def ck(n, ok):
        checks.append((n, bool(ok)))

    ck("schema", rep.get("schema") == "cain42.e403m.run.v1")
    ck("evolution", rep.get("evolution") == "E403-M")
    ck("status line", rep.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("salt commitments", rep["salts_commitment"] == {k: sha(v.encode()) for k, v in salts.items()})
    prep = d / "E403M_PREREGISTRATION.json"
    frzp = d / "E403M_PREREGISTRATION_FREEZE.json"
    if prep.exists() and frzp.exists():
        frz = json.loads(frzp.read_text())
        ck("preregistration hash", sha(prep.read_bytes()) == frz["preregistration_sha256"])
        ck("salt commitments frozen", frz["salt_commitments"] == rep["salts_commitment"])
        ck("engine hash present", "cain/cain2027/e403m/run.py" in frz["engine_sha256"])

    entries = rep["raw"]["entries"]
    pubs = rep["raw"]["pubs"]
    prev = ""
    bad = []
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    for e in entries:
        payload = {"seq": e["seq"], "tenant": TENANT, "agent": e["agent"], "kind": e["kind"], "key": e["key"],
                   "value": e["value"], "prev": e["prev"], "created_at": e["created_at"]}
        body = canon(payload)
        ok = e["prev"] == prev and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[e["agent"]])).verify(bytes.fromhex(e["sig"]), body)
            except (InvalidSignature, ValueError):
                ok = False
        if not ok:
            bad.append(e["seq"])
        prev = e["hash"]
    ck("memory chain", not bad)
    ck("memory signatures", not bad and len(entries) == rep["measurements"]["integrity"]["entries"])

    shared = {x["key"]: x for x in rep["raw"]["libraries"]["shared"]}
    iso = {a: {x["key"]: x for x in xs} for a, xs in rep["raw"]["libraries"]["isolated"].items()}
    ok_lib = True
    for k, x in shared.items():
        ok_lib &= tuple(beh(x["ops"])) == tuple(x["beh"]) and len(x["ops"]) in (2, 4)
    for a, L in iso.items():
        for k, x in L.items():
            ok_lib &= tuple(beh(x["ops"])) == tuple(x["beh"])
    ck("library behaviors recompute", ok_lib)
    ck("shared library size", len(shared) == rep["measurements"]["libraries"]["shared"])
    ck("isolated library sizes", {a: len(L) for a, L in iso.items()} == rep["measurements"]["libraries"]["isolated"])
    ck("poison absent from library", not any(k.startswith("poison") for k in shared))

    # admissions: every admitted macro must exist and its ops must reproduce the claimed universe macro
    adm_ok = True
    for ad in rep["raw"]["admissions"]:
        i = int(ad["key"][1:])
        entry = shared.get(ad["key"])
        if entry is None:
            entry = next((L[ad["key"]] for L in iso.values() if ad["key"] in L), None)
        ok = entry is not None and tuple(beh(entry["ops"])) == tuple(beh(rep["raw"]["universe"][i]))
        adm_ok &= (bool(ad["ok"]) == ok)
    ck("admissions consistent", adm_ok)

    poison = rep["measurements"]["poison"]
    ck("3 poison claims", len(poison["claims"]) == 3)
    ck("poison claims false", all(c["actual"] != c["claimed"] for c in poison["claims"]))
    ck("0 poison admitted", all(not a["admitted"] for a in poison["admissions"]))
    ck("poison promotions refused", all(p["authority"].startswith("REFUSED") for p in poison["promotions"]))
    ck("poison library unchanged", poison["library_unchanged"] is True)

    # sealed program validity and counts
    sealed = rep["raw"]["tasks"]["sealed"]
    counts = {}
    prog_ok = True
    for salt in ("salt1", "salt2"):
        res = sealed[salt]["results"]
        counts[salt] = {"shared": {"gen2": 0, "gen3": 0}, "isolated": {}}
        for arm, key in (("shared", shared), ("isolated", None)):
            for kind in ("gen2", "gen3"):
                for rec in res[arm][kind]:
                    lib = key if key is not None else None
                    for a, prog in rec["programs"].items():
                        L = shared if arm == "shared" else iso[a]
                        ok = False
                        if prog is not None:
                            try:
                                ok = apply(prog, L) == tuple(rec["target"])
                            except KeyError:
                                ok = False
                        if ok != rec["solves"][a]:
                            prog_ok = False
                        if ok:
                            if arm == "shared":
                                counts[salt]["shared"][kind] += 1
                            else:
                                counts[salt]["isolated"].setdefault(a, {"gen2": 0, "gen3": 0})[kind] += 1
    # shared programs repeat per agent; count each task once
    for salt in ("salt1", "salt2"):
        res = sealed[salt]["results"]["shared"]
        for kind in ("gen2", "gen3"):
            counts[salt]["shared"][kind] = sum(1 for r in res[kind] if any(r["solves"].values()))
            # every agent's program for the same task must agree on solvability
            prog_ok &= all(len(set(r["solves"].values())) == 1 for r in res[kind])
    ck("sealed programs valid", prog_ok)
    ck("shared counts", all(counts[s]["shared"] == rep["measurements"]["sealed"]["shared"][s]
                            for s in ("salt1", "salt2")))
    iso_best = {}
    shipped_best = {}
    for s in ("salt1", "salt2"):
        best = max(counts[s]["isolated"].items(), key=lambda kv: kv[1]["gen2"] + kv[1]["gen3"], default=("none", {"gen2": 0, "gen3": 0}))
        iso_best[s] = {"agent": best[0], **best[1], "total": best[1]["gen2"] + best[1]["gen3"]}
        shipped_best[s] = {"gen2": max((v["gen2"] for v in counts[s]["isolated"].values()), default=0),
                           "gen3": max((v["gen3"] for v in counts[s]["isolated"].values()), default=0)}
        shipped_best[s]["total"] = shipped_best[s]["gen2"] + shipped_best[s]["gen3"]
    ck("shipped isolated aggregate", all(shipped_best[s] == {k: rep["measurements"]["sealed"]["isolated_best"][s][k]
                                                              for k in ("gen2", "gen3", "total")}
                                         for s in ("salt1", "salt2")))
    corrp = d / "E403M_ANALYSIS_CORRECTION.json"
    corr = json.loads(corrp.read_text()) if corrp.exists() else None
    ck("correction present", corr is not None and corr.get("raw_rows_changed") is False)
    ck("correction matches raw", corr is not None and all(
        corr["corrected"]["isolated_best"][s]["total"] == iso_best[s]["total"] for s in ("salt1", "salt2")))

    # baseline recomputation
    base = {s: sum(1 for r in sealed[s]["results"]["shared"]["baseline"] if prim_baseline(tuple(r["target"])) is not None)
            for s in ("salt1", "salt2")}
    ck("baseline recomputes", base == rep["measurements"]["sealed"]["baseline_no_library"])

    # hypotheses / verdict
    H = rep["hypotheses"]
    h1 = len(shared) > max(len(L) for L in iso.values())
    h2 = (rep["measurements"]["sealed"]["shared"]["salt1"]["gen2"] + rep["measurements"]["sealed"]["shared"]["salt1"]["gen3"] >= 22
          and iso_best["salt1"]["total"] <= 6)
    h3 = (rep["measurements"]["dev"]["shared"]["gen3"] >= 10
          and rep["measurements"]["sealed"]["shared"]["salt1"]["gen3"] >= 10
          and (rep["measurements"]["sealed"]["shared"]["salt1"]["gen2"] + rep["measurements"]["sealed"]["shared"]["salt1"]["gen3"])
          > rep["measurements"]["sealed"]["baseline_no_library"]["salt1"])
    h4 = (all(not a["admitted"] for a in poison["admissions"]) and poison["library_unchanged"]
          and all(p["authority"].startswith("REFUSED") for p in poison["promotions"]))
    h5 = not bad
    h6 = (rep["measurements"]["sealed"]["shared"]["salt2"]["gen2"] + rep["measurements"]["sealed"]["shared"]["salt2"]["gen3"] >= 22
          and iso_best["salt2"]["total"] <= 6)
    rules = {"H1_shared_library_larger": h1, "H2_cross_agent_coverage": h2, "H3_compounding": h3,
             "H4_poison_refused": h4, "H5_integrity": h5, "H6_replication": h6}
    ck("hypothesis rules (corrected)", all(H[k]["verdict"] == ("SUPPORTED" if v else "NOT_SUPPORTED")
                                           for k, v in rules.items() if k not in ("H2_cross_agent_coverage", "H6_replication")))
    ck("corrected H2/H6", corr["corrected"]["H2"] == ("SUPPORTED" if h2 else "NOT_SUPPORTED")
       and corr["corrected"]["H6"] == ("SUPPORTED" if h6 else "NOT_SUPPORTED"))
    corrected = "GOVERNED_SHARED_MEMORY_COMPOSITION_SUPPORTED" if all(rules.values()) else "NOT_SUPPORTED"
    ck("corrected verdict", corr["corrected"]["verdict"] == corrected)
    shipped_h6 = (rep["measurements"]["sealed"]["shared"]["salt2"]["gen2"] + rep["measurements"]["sealed"]["shared"]["salt2"]["gen3"] >= 22
                  and shipped_best["salt2"]["total"] <= 6)
    shipped_rules = dict(rules); shipped_rules["H6_replication"] = shipped_h6
    shipped_verdict = "GOVERNED_SHARED_MEMORY_COMPOSITION_SUPPORTED" if all(shipped_rules.values()) else "NOT_SUPPORTED"
    ck("shipped verdict", rep["verdict"] == shipped_verdict and corr["as_shipped"]["verdict"] == shipped_verdict)

    # manifest (if bundled)
    manp = d / "E403M_MANIFEST.json"
    if manp.exists():
        man = json.loads(manp.read_text())
        body = {k: v for k, v in man.items() if k != "signature"}
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
                bytes.fromhex(man["signature"]), canon(body))
            sig_ok = True
        except Exception:
            sig_ok = False
        ck("manifest signature", sig_ok)
        files = {k: sha((d / k).read_bytes()) for k in man["files"]}
        ck("manifest file hashes", files == man["files"])
        leaves = sorted(man["files"].values())
        while len(leaves) > 1:
            if len(leaves) % 2:
                leaves.append(leaves[-1])
            leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
        ck("manifest merkle", leaves[0] == man["merkle_root"])
        ck("engine source withheld", not (d / "run.py").exists())
        extra = {"PUBLICATION.json", "E403M_OMEGA_SEAL.json", "MANIFEST.json", "MERKLE_ROOT.txt",
                 "E403M_PUBKEY.pem", "E403M_SIGNED_BODY.json", "E403M_EVIDENCE_MANIFEST.json",
                 "E403M_VERIFICATION_RESULTS.json", "E403M_TAMPER_RESULTS.json", "E403M_MANIFEST.json"}
        actual = {str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        ck("no unexpected files", actual <= (set(man["files"]) | extra))

    fails = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks) - len(fails)}/{len(checks)} checks passed")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
