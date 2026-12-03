#!/usr/bin/env python3
"""Standalone verifier for LEV-2 (improver improvisation). Stdlib + cryptography only.

    python3 -I verify_lev2_offline.py <bundle-dir>

Re-derives the whole preregistered analysis from LEV2_ROWS.json, checks the signed manifest,
the Merkle root and the result file, and exits 0 only if every recomputed number matches.
It imports no CAIN code.
"""
from __future__ import annotations

import hashlib
import json
import sys
from math import comb
from pathlib import Path

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
except Exception:  # pragma: no cover
    Ed25519PublicKey = None

F = []
S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ARMS = ("R0", "LS", "RS", "CL_P0", "CL_P1", "CL_P2")


def ck(ok, why):
    if not ok:
        F.append(why)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def auc(c):
    return sum(c[1:]) / (len(c) - 1)


def sign_p(d):
    w = sum(1 for x in d if x > 0)
    n = sum(1 for x in d if x != 0)
    return (sum(comb(n, k) for k in range(w, n + 1)) / 2 ** n) if n else 1.0, w, n


def boot(d, B=10000):
    import random
    r = random.Random(20261130)
    m = sorted(sum(r.choice(d) for _ in d) / len(d) for _ in range(B))
    return [round(m[int(0.025 * B)], 4), round(m[int(0.975 * B)], 4)]


def analyse(rows):
    A_ = lambda arm: [auc(r["curves"][arm]) for r in rows]
    C_ = lambda arm: [r["capacity"][arm]["mean_proposal_yield"] for r in rows]
    tests = {
        "H1": (A_("CL_P0"), A_("LS")), "H2": (A_("CL_P1"), A_("CL_P0")),
        "H2c": (C_("CL_P1"), C_("CL_P0")), "H3": (A_("CL_P2"), A_("CL_P1")),
        "H3c": (C_("CL_P2"), C_("CL_P1")), "H4": (A_("CL_P1"), A_("RS")),
        "H5": (A_("CL_P0"), A_("R0")),
    }
    res = {}
    for h, (a, b) in tests.items():
        d = [x - y for x, y in zip(a, b)]
        p, w, n = sign_p(d)
        res[h] = dict(mean_diff=round(sum(d) / len(d), 4), wins=w, non_ties=n,
                      p=round(p, 5), ci95=boot(d))
    order = sorted(res, key=lambda h: res[h]["p"])
    m, alive = len(order), True
    for i, h in enumerate(order):
        ok = alive and res[h]["p"] <= 0.05 / (m - i) and res[h]["mean_diff"] > 0
        res[h]["holm_pass"] = ok
        res[h]["holm_threshold"] = round(0.05 / (m - i), 5)
        alive = alive and ok
    v = "IMPROVER_IMPROVED" if res["H2"]["holm_pass"] and res["H2c"]["holm_pass"] else "IMPROVER_NOT_IMPROVED"
    if v == "IMPROVER_IMPROVED" and res["H3"]["holm_pass"] and res["H3c"]["holm_pass"]:
        v = "THIRD_ORDER"
    summ = dict(
        auc_mean={a: round(sum(A_(a)) / len(rows), 4) for a in ARMS},
        auc_by_generation={a: [round(sum(r["curves"][a][g] for r in rows) / len(rows), 4) for g in range(1, 7)] for a in ARMS},
        capacity_mean={a: round(sum(C_(a)) / len(rows), 4) for a in ARMS[1:]},
        claude_valid_proposals={p: sum(r["llm"][p]["n_valid"] for r in rows) for p in ("CL_P0", "CL_P1", "CL_P2")},
        claude_cost_usd=round(sum(r["llm"][p]["cost_usd"] for r in rows for p in r["llm"] if not r["llm"][p]["cached"]), 4),
    )
    return res, v, summ


def main(d):
    d = Path(d)
    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: man[k] for k in ("schema", "study", "name", "files", "public_key") if k in man}
    pk = man.get("public_key")
    ck(man.get("schema") == "cain42.lev2.manifest.v1", "manifest schema")
    ck(man.get("study") == "LEV-2", "manifest study")
    if Ed25519PublicKey is not None and pk:
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(pk)).verify(
                bytes.fromhex(man["signature"]), canon(body))
        except Exception as e:  # noqa: BLE001
            F.append(f"manifest signature: {e}")
    else:
        F.append("no cryptography / public key")
    fs = man.get("files") or {}
    for name, h in fs.items():
        p = d / name
        ck(p.is_file(), f"missing {name}")
        if p.is_file():
            ck(sha(p.read_bytes()) == h, f"hash {name}")
    ck(set(fs) == {p.name for p in d.iterdir() if p.is_file() and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt")},
       "manifest file set")
    root = (d / "MERKLE_ROOT.txt").read_text().strip()
    ck(root == sha("".join(sorted(fs.values())).encode()), "merkle root")

    rows = json.loads((d / "LEV2_ROWS.json").read_text())
    result = json.loads((d / "LEV2_RESULT.json").read_text())
    prereg = json.loads((d / "LEV2_PREREGISTRATION.json").read_text())
    ck(len(rows) == 24, "24 lineages")
    ck(result.get("lineages") == 24, "result lineages")
    ck(result.get("rows_sha256") == sha((d / "LEV2_ROWS.json").read_bytes()), "rows sha")
    ck(result.get("prereg_sha256") == sha((d / "LEV2_PREREGISTRATION.json").read_bytes()), "prereg sha")
    ck(prereg.get("schema") == "cain42.lev2.prereg.v1", "prereg schema")
    ck(prereg.get("hypotheses", {}).get("H3c", "").startswith("CL_P2"), "prereg H3c text")
    ck(result.get("status_line") == S, "status line")
    for r in rows:
        ck(len(r["curves"]) == 6 and all(len(v) == 7 for v in r["curves"].values()), f"curves {r.get('seed')}")
        ck(r["curves"].keys() == set(ARMS), f"arms {r.get('seed')}")

    res, v, summ = analyse(rows)
    ck(result.get("verdict") == v, f"verdict {result.get('verdict')} != {v}")
    ck(result.get("hypotheses") == res, "hypotheses")
    ck(result.get("summary") == summ, "summary")
    # the sealed negative must not be silently presented as a win
    ck(v == "IMPROVER_NOT_IMPROVED", f"unexpected verdict {v}")

    if F:
        print("LEV2 FAIL")
        for x in F:
            print(" -", x)
        return 1
    print(f"LEV2 OK · {v} · 24 lineages · "
          f"AUC CL_P0 {summ['auc_mean']['CL_P0']} vs LS {summ['auc_mean']['LS']} · "
          f"H1 p {res['H1']['p']} · H2 {res['H2']['mean_diff']:+.4f} · H3c p {res['H3c']['p']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
