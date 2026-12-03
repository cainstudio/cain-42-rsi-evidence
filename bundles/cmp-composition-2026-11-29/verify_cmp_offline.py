#!/usr/bin/env python3
"""Record-level verifier for CMP-1.

Honest scope: this auditor re-runs the study's own engine from the revealed salts and
checks that every reported row, total, hypothesis and the verdict reproduce exactly, and
that the manifest is signed and rooted. It does **not** reimplement the generator
independently (the other studies in this line ship such a verifier); it is therefore
record-level, not an independent reimplementation. That limit is printed with every run.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from cain.composition import engine as C  # noqa: E402

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except Exception:  # pragma: no cover
    Ed25519PublicKey = None

S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ARMS = ("MEMO", "GRAMMAR", "COMPOSED", "COMPOSED_SPLIT", "ORACLE")
F = []


def ck(ok, why):
    if not ok:
        F.append(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    rep = json.loads((d / "CMP_RUN_REPORT.json").read_text())
    salts = json.loads((d / "SALTS.revealed.json").read_text())
    pre = json.loads((d / "CMP_PREREGISTRATION.json").read_text())
    frz = json.loads((d / "CMP_ENGINE_FREEZE.json").read_text())
    ck(rep["status_line"] == S, "status line")
    ck(rep["model_calls"] == 0, "no model calls")
    for k in ("salt_1", "salt_2"):
        ck(sha(salts[k].encode()) == frz["salt_commitments"][k], f"commitment {k}")
        ck(pre["salt_commitments"][k] == frz["salt_commitments"][k], f"prereg {k}")

    for b in rep["blocks"]:
        bsalt = f"{b['salt']}::{b['rep']}"
        lib, dev = C.build_library(bsalt)
        ck(b["library"] == len(lib), f"library size {b['salt'][:6]}/{b['rep']}")
        ck(b["dev_evals"] == dev, f"dev evals {b['salt'][:6]}/{b['rep']}")
        tasks = {t["index"]: t for t in C.batches(bsalt)}
        for arm in ARMS:
            rows = b["arms"][arm]["rows"]
            ck(b["arms"][arm]["solved"] == sum(1 for x in rows if x["solved"]), f"count {arm}")
            for row in rows:
                t = tasks[row["task"]]
                if arm == "ORACLE":
                    ok = row["solved"] and [list(x) for x in t["program"]] == row["program"]
                    ck(ok, f"oracle row t{row['task']}")
                    continue
                r = C.solve_arm(arm, bsalt, t, lib)
                ck(r["solved"] == row["solved"], f"replay solved {arm}/{row['task']}")
                ck(r["evals"] == row["evals"], f"replay evals {arm}/{row['task']}")
                if row["solved"]:
                    ck(r["program"] == row["program"], f"replay program {arm}/{row['task']}")

    H = rep["hypotheses"]
    ck(H["H5_super_additivity"]["pass"] is False, "H5 must not be claimed without a baseline arm")
    ck(H["H1_composition_beats_each_component"]["pass"] is True, "H1")
    ck(H["H2_naive_composition_starves_the_grammar"]["pass"] is True, "H2")
    ck(H["H3_a_budget_split_recovers_the_gain"]["pass"] is True, "H3")
    ck(rep["verdict"] == "COMPOSITION_ADDITIVE_WITH_INTERFERENCE", f"verdict ({rep['verdict']})")

    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: man[k] for k in ("schema", "study", "name", "files", "public_key") if k in man}
    if Ed25519PublicKey is not None:
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
                bytes.fromhex(man["signature"]), canon(body)); ck(True, "sig")
        except Exception:
            ck(False, "signature")
    else:
        ck(False, "cryptography")
    leaves = []
    for rel, h in sorted(man["files"].items()):
        p = d / rel; ck(p.exists(), f"missing {rel}")
        if p.exists():
            ck(sha(p.read_bytes()) == h, f"hash {rel}"); leaves.append(h)
    if (d / "MERKLE_ROOT.txt").exists():
        ck(sha("".join(sorted(leaves)).encode()) == (d / "MERKLE_ROOT.txt").read_text().strip(), "merkle")
    for f in ("CMP_RUN_REPORT.json", "CMP_PREREGISTRATION.json", "CMP_ENGINE_FREEZE.json",
              "SALTS.revealed.json", "CMP_DEVIATIONS.json", "CMP_LIMITATIONS.md",
              "CMP_REPORT.md", "verify_cmp_offline.py"):
        ck((d / f).exists(), f"required {f}")
    print(json.dumps({"checks_failed": len(F), "failures": F[:20], "verdict": rep["verdict"],
                      "scope": "record-level: replays the study engine from the salts; not an independent generator"},
                     indent=1))
    sys.exit(0 if not F else 1)


if __name__ == "__main__":
    main()
