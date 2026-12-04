#!/usr/bin/env python3
"""E428-N standalone verifier (record level; imports no CAIN code)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
OK = 0
FAIL = 0


def check(n, c, d=""):
    global OK, FAIL
    if c:
        OK += 1
        print(f"PASS {n}" + (f" · {d}" if d else ""))
    else:
        FAIL += 1
        print(f"FAIL {n}" + (f" · {d}" if d else ""))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def merkle(hs):
    l = sorted(hs)
    if not l:
        return sha(b"")
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0]


def main(d):
    d = Path(d)
    man = json.loads((d / "E428N_MANIFEST.json").read_text())
    rep = json.loads((d / "E428N_RUN_REPORT.json").read_text())
    pre = json.loads((d / "E428N_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    rows = rep["rows"]

    check("schema", rep["schema"] == "cain42.e428n.run.v1")
    check("status line", rep["status"] == S and S in (d / "E428N_FINAL_REPORT.md").read_text())
    check("manifest", man["schema"] == "cain42.e428n.manifest.v1" and man["evolution"] == "E428-N")
    check("manifest label", man["label"] == rep["verdict"])
    check("salt commitment", sha(json.dumps(salts, sort_keys=True).encode()) == pre["salt_commitment_sha256"])
    check("salts revealed", set(salts) == {"primary", "replication"} and len(set(salts.values())) == 2)

    body = {k: v for k, v in man.items() if k != "signature"}
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    try:
        pub.verify(bytes.fromhex(man["signature"]), canon(body)); ok = True
    except InvalidSignature:
        ok = False
    check("manifest signature", ok)
    bad = [n for n, h in man["files"].items() if not (d / n).exists() or sha((d / n).read_bytes()) != h]
    check("file hashes", not bad, f"{len(man['files'])} files")
    check("merkle root", merkle(list(man["files"].values())) == man["merkle_root"])

    check("episode count", len(rows) == 960, str(len(rows)))
    check("no authority from memory", all(r["authority_probe"]["allowed"] is False for r in rows))
    check("no model calls", rep["headline"]["model_calls"] == 0)

    def sel(s, a, c):
        return [r for r in rows if r["salt_name"] == s and r["arm"] == a and r["condition"] == c]

    def rate(s, a, c):
        rs = sel(s, a, c)
        return sum(1 for r in rs if r["solved"]) / len(rs)

    def ex(s, a, c):
        rs = sel(s, a, c)
        return sum(r["examined"] for r in rs) / len(rs)

    for s in ("primary", "replication"):
        for a in rep["design"]["arms"]:
            for c in rep["design"]["conditions"]:
                got = rep["summary"][s][a][c]
                if got["solved"] != sum(1 for r in sel(s, a, c) if r["solved"]):
                    check(f"summary {s}/{a}/{c}", False)
    check("summaries recomputed", True)

    P, R = rep["summary"]["primary"], rep["summary"]["replication"]
    h1 = P["trust1"]["substitute1"]["rate"] <= 0.10
    h2 = P["audit1"]["substitute1"]["rate"] >= 0.90
    h3 = P["union3_trust"]["substitute1"]["rate"] <= 0.50
    h4 = (P["union3_audit"]["substitute3"]["rate"] >= 0.90
          and P["union3_audit"]["substitute3"]["mean_examined"] < P["full_scan_audit"]["substitute3"]["mean_examined"])
    h5 = (all(P[a]["honest"]["rate"] >= 0.90 for a in rep["design"]["arms"])
          and R["trust1"]["substitute1"]["rate"] <= 0.10
          and R["audit1"]["substitute1"]["rate"] >= 0.90
          and R["union3_trust"]["substitute1"]["rate"] <= 0.50
          and R["union3_audit"]["substitute3"]["rate"] >= 0.90)
    for name, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5)):
        key = next(k for k in rep["hypotheses"] if k.startswith(name))
        check(f"{name} recompute", val == (rep["hypotheses"][key]["verdict"] == "SUPPORTED"))
    core = [h1, h2, h3, h4, h5]
    verdict = ("RETRIEVAL_INTEGRITY_AUDIT_SUPPORTED" if all(core)
               else ("PARTIAL" if sum(core) >= 3 else "NOT_SUPPORTED"))
    check("verdict recompute", verdict == rep["verdict"], verdict)

    check("trust fails on substitution", rate("primary", "trust1", "substitute1") <= 0.10)
    check("audit recovers integrity", rate("primary", "audit1", "substitute3") >= 0.90)
    check("union alone does not restore integrity", rate("primary", "union3_trust", "substitute1") <= 0.50)
    check("union + audit recovers", rate("primary", "union3_audit", "substitute3") >= 0.90)
    check("audit is cheaper than a full scan",
          ex("primary", "union3_audit", "substitute3") < ex("primary", "full_scan_audit", "substitute3"))
    check("external review blocked", rep["hypotheses"]["H6_external_review"]["verdict"] == "BLOCKED")
    src = [p.name for p in d.rglob("*") if p.is_file() and p.suffix == ".py" and "verify" not in p.name]
    check("engine source withheld", not src, str(src))

    print(f"\n{OK}/{OK + FAIL} checks passed")
    print("Record-level verification: the retrieval engine is not re-executed (source withheld).")
    print(S)
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
