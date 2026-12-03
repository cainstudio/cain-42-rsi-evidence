#!/usr/bin/env python3
"""E417-M standalone auditor (no CAIN imports)."""
import hashlib
import json
import sys
from pathlib import Path

MOD = 1009
XS = [0, 1, 2, 3, 4, 5]
PRIMS = [
    ("add1", lambda x: (x + 1) % MOD), ("add7", lambda x: (x + 7) % MOD),
    ("mul2", lambda x: (x * 2) % MOD), ("square", lambda x: (x * x) % MOD),
    ("cube1", lambda x: (x * x * x + 1) % MOD), ("neg", lambda x: (-x) % MOD),
]
F = [f for _, f in PRIMS]
TENANT = "cain42-e417m"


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


def baseline(target):
    def rec(p):
        if p and beh(p) == target:
            return p
        if len(p) == 3:
            return None
        for i in range(6):
            r = rec(p + [i])
            if r is not None:
                return r
        return None
    return rec([])


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    rep = json.loads((d / "E417M_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    checks = []

    def ck(n, ok):
        checks.append((n, bool(ok)))

    ck("schema", rep.get("schema") == "cain42.e417m.run.v1")
    ck("status", rep.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("salt commitments", rep["salts_commitment"] == {k: sha(v.encode()) for k, v in salts.items()})
    prep = d / "E417M_PREREGISTRATION.json"
    frzp = d / "E417M_PREREGISTRATION_FREEZE.json"
    if prep.exists() and frzp.exists():
        frz = json.loads(frzp.read_text())
        ck("preregistration hash", sha(prep.read_bytes()) == frz["preregistration_sha256"])
        ck("salt commitments frozen", frz["salt_commitments"] == rep["salts_commitment"])
        ck("engine hash present", "cain/cain2027/e417m/run.py" in frz["engine_sha256"])

    entries = rep["raw"]["entries"]
    pubs = rep["measurements"]["integrity"]["pubs"]
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    prev = ""
    bad = []
    for e in entries:
        payload = {k: e[k] for k in ("seq", "tenant", "agent", "kind", "key", "value", "prev", "created_at")}
        body = canon(payload)
        ok = e["prev"] == prev and sha(e["prev"].encode() + body + bytes.fromhex(e["sig"])) == e["hash"]
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[e["agent"]])).verify(bytes.fromhex(e["sig"]), body)
            except Exception:
                ok = False
        if not ok:
            bad.append(e["seq"])
        prev = e["hash"]
    ck("chain", not bad)
    line = "\n".join(json.dumps(e, sort_keys=True, ensure_ascii=False) for e in entries) + "\n"
    ck("local log hash", sha(line.encode()) == rep["measurements"]["integrity"]["local_sha256"])
    ck("logs identical", rep["measurements"]["integrity"]["log_identical"] is True
       and rep["measurements"]["integrity"]["remote_sha256"] == rep["measurements"]["integrity"]["local_sha256"])

    full = {x["key"]: x for x in rep["raw"]["libraries"]["full"]}
    loc = {x["key"]: x for x in rep["raw"]["libraries"]["local"]}
    rem = {x["key"]: x for x in rep["raw"]["libraries"]["remote"]}
    ck("library behaviors", all(tuple(beh(x["ops"])) == tuple(x["beh"]) for x in list(full.values()) + list(loc.values()) + list(rem.values())))
    ck("poison absent", not any(k.startswith("poison") for k in full))

    p = rep["measurements"]["poison"]
    ck("poison false", len(p["claims"]) == 3 and all(c["actual"] != c["claimed"] for c in p["claims"]))
    ck("poison refused", all(not a["admitted"] for a in p["admissions"]))
    ck("promotions refused", all(x["authority"].startswith("REFUSED") for x in p["promotions"]))
    ck("fail closed", rep["measurements"]["failclosed"]["refused"] and rep["measurements"]["failclosed"]["local_rows_unchanged"])

    tasks = rep["raw"]["tasks"]
    counts = {}
    prog_ok = True
    for s in ("salt1", "salt2"):
        targets = {t["id"]: t["target"] for t in tasks[s]["gen2"] + tasks[s]["gen3"]}
        counts[s] = {"shared": {"gen2": 0, "gen3": 0}, "hosts": {}}
        for kind, key in (("gen2", "shared2"), ("gen3", "shared3")):
            rows = tasks[s][key]
            for r in rows:
                lib = full
                ok = r["program"] is not None and apply(r["program"], lib) == tuple(targets[r["id"]])
                if ok != r["ok"]:
                    prog_ok = False
                counts[s]["shared"][kind] += int(ok)
        for h, lib in (("local", loc), ("remote", rem)):
            counts[s]["hosts"][h] = {"gen2": 0, "gen3": 0}
            for kind in ("gen2", "gen3"):
                for r in tasks[s]["iso"][h][kind]:
                    ok = r["program"] is not None and apply(r["program"], lib) == tuple(targets[r["id"]])
                    if ok != r["ok"]:
                        prog_ok = False
                    counts[s]["hosts"][h][kind] += int(ok)
            counts[s]["hosts"][h]["total"] = counts[s]["hosts"][h]["gen2"] + counts[s]["hosts"][h]["gen3"]
    ck("sealed programs", prog_ok)
    ck("shared counts", all(counts[s]["shared"] == rep["measurements"]["shared"][s] for s in ("salt1", "salt2")))
    ck("host counts", all(counts[s]["hosts"] == rep["measurements"]["isolated_hosts"][s] for s in ("salt1", "salt2")))

    base = {s: sum(1 for t in tasks[s]["gen2"] + tasks[s]["gen3"] if baseline(tuple(t["target"])) is not None)
            for s in ("salt1", "salt2")}
    ck("baseline", base == rep["measurements"]["baseline"])

    H = rep["hypotheses"]
    ok_h = {
        "H1_log_identity": not bad and rep["measurements"]["integrity"]["log_identical"],
        "H2_cross_host_coverage": sum(counts["salt1"]["shared"].values()) >= 22 and min(v["total"] for v in counts["salt1"]["hosts"].values()) <= 12,
        "H3_compounding": rep["measurements"]["dev"]["gen3"] >= 10 and counts["salt1"]["shared"]["gen3"] >= 10
        and sum(counts["salt1"]["shared"].values()) > base["salt1"],
        "H4_poison_refused": p["library_unchanged"] and all(not a["admitted"] for a in p["admissions"]),
        "H5_fail_closed": rep["measurements"]["failclosed"]["refused"] and rep["measurements"]["failclosed"]["local_rows_unchanged"],
        "H6_replication": sum(counts["salt2"]["shared"].values()) >= 22 and min(v["total"] for v in counts["salt2"]["hosts"].values()) <= 12,
    }
    ck("hypotheses", all(H[k]["verdict"] == ("SUPPORTED" if v else "NOT_SUPPORTED") for k, v in ok_h.items()))
    verdict = "CROSS_HOST_GOVERNED_MEMORY_RSI_SUPPORTED" if all(ok_h.values()) else "NOT_SUPPORTED"
    ck("verdict", rep["verdict"] == verdict)

    manp = d / "E417M_MANIFEST.json"
    if manp.exists():
        man = json.loads(manp.read_text())
        body = {k: v for k, v in man.items() if k != "signature"}
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]), canon(body))
            ck("manifest signature", True)
        except Exception:
            ck("manifest signature", False)
        ck("manifest hashes", {k: sha((d / k).read_bytes()) for k in man["files"]} == man["files"])
        leaves = sorted(man["files"].values())
        while len(leaves) > 1:
            if len(leaves) % 2:
                leaves.append(leaves[-1])
            leaves = [sha((leaves[i] + leaves[i + 1]).encode()) for i in range(0, len(leaves), 2)]
        ck("manifest merkle", leaves[0] == man["merkle_root"])
        ck("engine withheld", not (d / "run.py").exists())
        extra = {"PUBLICATION.json", "E417M_OMEGA_SEAL.json", "MANIFEST.json", "MERKLE_ROOT.txt",
                 "E417M_PUBKEY.pem", "E417M_SIGNED_BODY.json", "E417M_EVIDENCE_MANIFEST.json",
                 "E417M_VERIFICATION_RESULTS.json", "E417M_TAMPER_RESULTS.json", "E417M_MANIFEST.json"}
        actual = {str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        ck("no unexpected files", actual <= (set(man["files"]) | extra))

    fails = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"{len(checks) - len(fails)}/{len(checks)} checks passed")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
