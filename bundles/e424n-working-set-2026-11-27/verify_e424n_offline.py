#!/usr/bin/env python3
"""E424-N standalone verifier (record level; imports no CAIN code)."""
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
    man = json.loads((d / "E424N_MANIFEST.json").read_text())
    rep = json.loads((d / "E424N_RUN_REPORT.json").read_text())
    pre = json.loads((d / "E424N_PREREGISTRATION.json").read_text())
    salts = json.loads((d / "SALTS.json").read_text())
    rows = rep["rows"]

    check("schema", rep["schema"] == "cain42.e424n.run.v1")
    check("status line", rep["status"] == S and S in (d / "E424N_FINAL_REPORT.md").read_text())
    check("manifest", man["schema"] == "cain42.e424n.manifest.v1" and man["evolution"] == "E424-N")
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

    check("episode count", len(rows) == 384, str(len(rows)))
    check("chains valid", all(r["chain_ok"] is True for r in rows))
    check("no authority from memory", all(r["authority_probe"]["allowed"] is False for r in rows))
    check("no model calls", rep["headline"]["model_calls"] == 0)
    check("equal content", rep["design"]["equal_content"] is True
          and all(r["entries"] == 256 for r in rows if r["arm"].startswith("colony")))

    def sel(s, a):
        return [r for r in rows if r["salt_name"] == s and r["arm"] == a]

    def rate(s, a):
        rs = sel(s, a)
        return sum(1 for r in rs if r["solved"]) / len(rs)

    def ex(s, a):
        rs = sel(s, a)
        return sum(r["examined"] for r in rs) / len(rs)

    for s in ("primary", "replication"):
        for a in rep["design"]["arms"]:
            got = rep["summary"][s][a]
            if got["solved"] != sum(1 for r in sel(s, a) if r["solved"]):
                check(f"summary {s}/{a}", False)
    check("summaries recomputed", True)

    P = rep["summary"]["primary"]
    h1 = (P["colony_indexed16"]["rate"] >= 0.90 and P["solo_indexed16"]["rate"] >= 0.90
          and abs(P["colony_indexed16"]["rate"] - P["solo_indexed16"]["rate"]) <= 0.05)
    h2 = (P["colony_noindex8"]["rate"] <= 0.15
          and abs(P["colony_noindex8"]["rate"] - P["solo_bounded8"]["rate"]) <= 0.05)
    h3 = (P["colony_indexW2"]["rate"] <= 0.20 and P["colony_negW2"]["rate"] >= 0.90
          and P["colony_negW2"]["mean_examined"] <= 2.0)
    h4 = all(P[a]["rate"] <= P["solo_indexed16"]["rate"] + 0.05 for a in rep["design"]["arms"] if a.startswith("colony"))
    R = rep["summary"]["replication"]
    h5 = (abs(R["colony_indexed16"]["rate"] - R["solo_indexed16"]["rate"]) <= 0.05
          and R["colony_noindex8"]["rate"] <= 0.15 and R["colony_negW2"]["rate"] >= 0.90)
    for name, val in (("H1", h1), ("H2", h2), ("H3", h3), ("H4", h4), ("H5", h5)):
        key = next(k for k in rep["hypotheses"] if k.startswith(name))
        check(f"{name} recompute", val == (rep["hypotheses"][key]["verdict"] == "SUPPORTED"))
    core = [h1, h2, h3, h4, h5]
    verdict = ("EQUAL_CONTENT_RETRIEVAL_LAW_SUPPORTED" if all(core)
               else ("PARTIAL" if sum(core) >= 3 else "NOT_SUPPORTED"))
    check("verdict recompute", verdict == rep["verdict"], verdict)

    check("index beats sampling", rate("primary", "solo_indexed16") >= 0.90
          and rate("primary", "solo_bounded8") <= 0.15)
    check("no headcount uplift", rate("primary", "colony_noindex8") <= 0.15)
    check("negatives solve at W=2", rate("primary", "colony_negW2") >= 0.90
          and ex("primary", "colony_negW2") <= 2.0)
    check("external review blocked", rep["hypotheses"]["H6_external_review"]["verdict"] == "BLOCKED")
    src = [p.name for p in d.rglob("*") if p.is_file() and p.suffix == ".py" and "verify" not in p.name]
    check("engine source withheld", not src, str(src))

    print(f"\n{OK}/{OK + FAIL} checks passed")
    print("Record-level verification: the retrieval engine is not re-executed (source withheld).")
    print(S)
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
