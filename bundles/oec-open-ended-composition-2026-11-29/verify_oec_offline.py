#!/usr/bin/env python3
"""OEC standalone auditor — imports no CAIN code.

    python3 -I verify_oec_offline.py <bundle-dir>

Checks: manifest signature and every file hash, the Merkle root, the salt commitment and prereg
hash, then re-derives H1-H7 from the exported per-salt rows. The engine is withheld (IP rule), so
training is attested by the engine hashes in OEC_ENGINE_FREEZE.json, not re-executed here.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
CHECKS = []


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def merkle(vals):
    l = sorted(vals)
    while len(l) > 1:
        if len(l) % 2:
            l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def ck(n, ok, d=""):
    CHECKS.append({"check": n, "ok": bool(ok), "detail": d})
    return bool(ok)


def main(b: Path):
    rep = json.loads((b / "OEC_RUN_REPORT.json").read_text())
    ck("status_line", rep.get("status") == S)

    man = json.loads((b / "MANIFEST.json").read_text())
    sig = man.pop("signature")
    pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
    try:
        pk.verify(bytes.fromhex(sig), canon(man))
        ck("manifest_signature", True)
    except Exception:
        ck("manifest_signature", False)
    files = man["files"]
    bad = [n for n, h in files.items() if not (b / n).exists() or sha((b / n).read_bytes()) != h]
    ck("file_hashes", not bad, ",".join(bad[:5]))
    listed = set(files) | {"MANIFEST.json", "MERKLE_ROOT.txt"}
    extra = sorted(p.name for p in b.iterdir() if p.is_file() and p.name not in listed)
    ck("no_unlisted_files", not extra, ",".join(extra[:5]))
    ck("merkle_root", merkle(list(files.values())) == man["merkle_root"])
    ck("merkle_root_file", (b / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])

    pre = json.loads((b / "OEC_PREREGISTRATION.json").read_text())
    frz = json.loads((b / "OEC_ENGINE_FREEZE.json").read_text())
    salts = json.loads((b / "SALTS_REVEALED.json").read_text())["salts"]
    ck("salt_commitment", [sha(s.encode()) for s in salts] == pre["salt_commitments"])
    ck("prereg_hash", sha((b / "OEC_PREREGISTRATION.json").read_bytes()) == frz["prereg_sha256"])
    ck("engine_hashes_recorded", all(len(h) == 64 for h in frz["engine"].values())
       and len(frz["engine"]) >= 3)

    d3 = rep["details"]["depth3"]
    lib = rep["details"]["libraries"]
    prog = rep["details"]["progression_depth3"]
    neg = rep["details"]["negative_control"]
    anc = rep["details"]["ancestor_rows"]
    h = rep["hypotheses"]
    ck("H1", h["H1_composition_reaches_depth"] == all(d3[s]["DEEP"] >= d3[s]["FLAT"] + 0.10 for s in salts))
    ck("H2", h["H2_verification_necessary"] == all(d3[s]["DEEP"] >= d3[s]["UNVERIFIED"] + 0.03 for s in salts))
    ck("H3", h["H3_ancestor_necessary"] == (bool(anc) and
        sum(1 for r in anc if r["necessary"]) / len(anc) >= 0.5))
    ck("H4", h["H4_open_ended_growth"] == all(
        len(lib[s]["DEEP"]) > len(lib[s]["FLAT"]) and prog[s]["after_cycle1"] < d3[s]["DEEP"] - 0.05
        for s in salts))
    ck("H5", h["H5_size_is_not_mechanism"] == all(d3[s]["DEEP"] >= d3[s]["BLOAT"] + 0.10 for s in salts))
    ck("H6", h["H6_restart_reproduces"] == all(rep["results"][s]["restart_identical"] for s in salts))
    ck("H7", h["H7_negative_transfer_refused"] == all(neg[s]["admitted"] == 0 for s in salts))
    gating = [k for k in h if k.startswith("H") and k != "H8_external_review"]
    want = "OPEN_ENDED_COMPOSITION_SUPPORTED" if all(h[k] for k in gating) else "NOT_SUPPORTED"
    ck("verdict_follows", rep["verdict"] == want, want)
    ck("two_salts", len(rep["results"]) == 2)
    ck("ancestor_consistency", all(r["drop"] == round(r["full"] - r["without_parent"], 4) for r in anc))
    ck("libraries_declared", all(lib[s]["FLAT"] == ["STUMP", "TREE2"] for s in salts))

    ok = all(c["ok"] for c in CHECKS)
    print(json.dumps({"study": "OEC", "ok": ok, "checks": len(CHECKS),
                      "passed": sum(c["ok"] for c in CHECKS),
                      "failures": [c["check"] for c in CHECKS if not c["ok"]],
                      "limit": "record-level: the engine is withheld; training is attested by hashes, "
                               "not re-executed", "status": S}, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
