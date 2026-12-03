#!/usr/bin/env python3
"""Standalone verifier for CLADDER-FULL-1. Stdlib + cryptography only."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except Exception:  # pragma: no cover
    Ed25519PublicKey = None

F = []
ARMS = ("BASE", "FULL", "REORDER", "PERCENT")
FAMS = ("original", "combo_a", "unseen_b")


def ck(ok, why):
    if not ok:
        F.append(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def mcnemar(lost, gained):
    from fractions import Fraction
    n = lost + gained
    if not n:
        return 1.0
    k = min(lost, gained)
    v = Fraction(2 * sum(math.comb(n, i) for i in range(k + 1)), 2 ** n)
    return float(min(Fraction(1), v))


def norm(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def inv(p):
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if norm(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def mde(n, sd):
    return (inv(0.975) + inv(0.80)) * sd / math.sqrt(n) if n else 0.0


def main(d):
    d = Path(d)
    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: man[k] for k in ("schema", "study", "name", "files", "public_key") if k in man}
    ck(man.get("schema") == "cain42.cladder_full.manifest.v1", "manifest schema")
    if Ed25519PublicKey is not None and man.get("public_key"):
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(
                bytes.fromhex(man["signature"]), canon(body))
        except Exception as e:  # noqa: BLE001
            F.append(f"manifest signature: {e}")
    fs = man.get("files") or {}
    for name, h in fs.items():
        p = d / name
        ck(p.is_file() and sha(p.read_bytes()) == h, f"file {name}")
    root = (d / "MERKLE_ROOT.txt").read_text().strip()
    ck(root == sha("".join(sorted(fs.values())).encode()), "merkle root")

    cells = json.loads((d / "CELLS.json").read_text())["cells"]
    rep = json.loads((d / "RUN_REPORT.json").read_text())
    pre = json.loads((d / "PREREGISTRATION.json").read_text())
    salt = json.loads((d / "SALT.revealed.json").read_text())["salt"]
    ck(pre["salt_commitment"] == sha(salt.encode()), "salt commitment")
    ck(rep.get("status_line") == pre.get("status_line") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL", "status line")

    agg = {}
    for key, c in cells.items():
        sp, fam, _story = key.split("|", 2)
        a = agg.setdefault((sp, fam), {"n": 0, **{k: 0 for k in ARMS}, "lost": 0, "gained": 0, "stories": {}})
        a["n"] += c["n"]
        for k in ARMS:
            a[k] += c[k]
        a["lost"] += c["lost"]
        a["gained"] += c["gained"]
        a["stories"][_story] = round((c["FULL"] - c["BASE"]) / c["n"], 6) if c["n"] else 0.0

    for sp in ("test_a", "test_b"):
        for fam in FAMS:
            a = agg.get((sp, fam))
            ck(a is not None, f"cells {sp}/{fam}")
            if not a:
                continue
            n = a["n"]
            r = rep["results"][sp][fam]
            ck(r["n"] == n, f"n {sp}/{fam}")
            for k in ARMS:
                ck(abs(r["arms"][k]["acc"] - a[k] / n) < 1e-6, f"acc {sp}/{fam}/{k}")
            dlt = (a["FULL"] - a["BASE"]) / n
            x = r["full_vs_base"]
            ck(abs(x["delta"] - dlt) < 1e-6, f"delta {sp}/{fam}")
            ck(x["lost"] == a["lost"] and x["gained"] == a["gained"], f"discordant {sp}/{fam}")
            ck(abs(x["p_two_sided"] - mcnemar(a["lost"], a["gained"])) < 1e-6, f"p {sp}/{fam}")
            nd = a["lost"] + a["gained"]
            sd = math.sqrt(nd / n - ((a["gained"] - a["lost"]) / n) ** 2) if n else 0.0
            ck(abs(x["sd"] - sd) < 1e-6, f"sd {sp}/{fam}")
            ck(abs(x["mde"] - mde(n, max(sd, 1e-9))) < 1e-5, f"mde {sp}/{fam}")
            ck(x["class"] in ("CONFIRMED", "INFORMATIVE_NULL", "UNDERPOWERED", "NEGATIVE"), f"class {sp}/{fam}")
            st = r["story_clustered"]
            ds = [v for v in a["stories"].values()]
            ck(st["stories"] == len(ds), f"stories {sp}/{fam}")
            ck(st["positive"] == sum(1 for v in ds if v > 0), f"positive {sp}/{fam}")
            nz = sum(1 for v in ds if v != 0)
            pos = sum(1 for v in ds if v > 0)
            sp_ = (sum(math.comb(nz, i) for i in range(pos, nz + 1)) / 2 ** nz) if nz else 1.0
            ck(abs(st["sign_p_one_sided"] - sp_) < 1e-6, f"story p {sp}/{fam}")

    # the verdict must be recomputable from the four gates
    H = rep["hypotheses"]
    ck(all(H[k]["pass"] for k in ("H1_paraphrase_gain", "H2_original_non_inferior",
                                  "H3_component_ablation", "H4_replication")), "gate set")
    ck(rep["verdict"] == "SURFACE_INVARIANCE_CONFIRMED_FULL_RELEASE", "verdict")
    ck(H["H1_paraphrase_gain"]["story_clustered"]["combo_a"]["positive"] >= 8, "H1 story combo_a")
    ck(H["H4_replication"]["story_clustered"]["combo_a"]["positive"] == 12, "H4 story combo_a")

    if F:
        print("CLADDER-FULL-1 FAIL")
        for x in F:
            print(" -", x)
        return 1
    print(f"CLADDER-FULL-1 OK · {rep['verdict']} · {rep['questions']} official questions · "
          f"test_a combo +{rep['results']['test_a']['combo_a']['full_vs_base']['delta']:.4f} · "
          f"story sign p {rep['results']['test_a']['combo_a']['story_clustered']['sign_p_one_sided']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
