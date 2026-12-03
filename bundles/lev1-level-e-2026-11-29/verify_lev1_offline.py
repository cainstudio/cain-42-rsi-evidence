#!/usr/bin/env python3
"""Standalone LEV-1 verifier (stdlib + cryptography). Imports no CAIN code.
Checks: manifest signature, file hashes, Merkle root, seed commitment, preregistration identity,
and recomputes every statistic and the verdict from LEV1_ROWS.json. Exit 0 only if all pass."""
import hashlib, json, math, random, sys
from pathlib import Path
D = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
ok = 0; bad = []
def chk(name, cond):
    global ok
    if cond: ok += 1
    else: bad.append(name)
def H(b): return hashlib.sha256(b).hexdigest()
man = json.loads((D / "MANIFEST.json").read_text())
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
body = json.dumps({k: v for k, v in man.items() if k != "signature"}, sort_keys=True, separators=(",", ":")).encode()
try:
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(bytes.fromhex(man["signature"]), body); sig = True
except Exception: sig = False
chk("manifest signature", sig)
for f, h in man["files"].items():
    chk(f"hash {f}", (D / f).exists() and H((D / f).read_bytes()) == h)
leaves = [bytes.fromhex(man["files"][f]) for f in sorted(man["files"])]
while len(leaves) > 1:
    if len(leaves) % 2: leaves.append(leaves[-1])
    leaves = [hashlib.sha256(leaves[i] + leaves[i + 1]).digest() for i in range(0, len(leaves), 2)]
chk("merkle root", leaves[0].hex() == man["merkle_root"] == (D / "MERKLE_ROOT.txt").read_text().strip())
pre = json.loads((D / "LEV1_PREREGISTRATION.json").read_text())
chk("prereg sha256 = committed value", H((D / "LEV1_PREREGISTRATION.json").read_bytes()) == man["prereg_sha256"])
seeds = json.loads((D / "LEV1_SEEDS_REVEALED.json").read_text())
chk("seed commitment", H(json.dumps(seeds).encode()) == pre["design"]["seeds_commitment"])
rows = json.loads((D / "LEV1_ROWS.json").read_text())
chk("12 lineages, one per committed seed", sorted(r["seed"] for r in rows) == sorted(seeds))
chk("every arm has 7 curve points", all(len(c) == 7 for r in rows for c in r["curves"].values()))
chk("R0 is the frozen baseline in every lineage", all(r["configs"]["R0"] == ["whole", "random", "all"] for r in rows))
chk("generation-0 score identical across arms (same start)", all(len({round(c[0], 9) for c in r["curves"].values()}) == 1 for r in rows))
def auc(c): return sum(c[1:]) / 6
def later(c): return c[6] - c[3]
def sign_p(d):
    d = [x for x in d if abs(x) > 1e-12]; n = len(d); k = sum(x > 0 for x in d)
    return (sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n if n else 1.0), k, n
res = json.loads((D / "LEV1_RESULT.json").read_text())
spec = {"H1": ("R1", "R0", auc, 0.03), "H2": ("R1", "R0", later, 0.0), "H3": ("R1", "RAND1", auc, None),
        "H4": ("R2", "R1", auc, 0.02), "H5": ("R2", "RAND2", auc, None)}
stats = {}
for h, (a, b, f, thr) in spec.items():
    d = [f(r["curves"][a]) - f(r["curves"][b]) for r in rows]
    p, k, n = sign_p(d); stats[h] = (round(sum(d) / len(d), 4), round(p, 6), k, n, thr)
    chk(f"{h} mean/p/wins recomputed", (res["hypotheses"][h]["mean"], res["hypotheses"][h]["p"], res["hypotheses"][h]["wins"], res["hypotheses"][h]["nonties"]) == stats[h][:4])
order = sorted(stats, key=lambda h: stats[h][1]); failed = False; verd = {}
for i, h in enumerate(order):
    m, p, _, _, thr = stats[h]
    good = (not failed) and p < 0.05 / (len(order) - i) and (thr is None or (m >= thr if thr else m > 0))
    verd[h] = "SUPPORTED" if good else "NOT_SUPPORTED"; failed = failed or not good
for h in spec: chk(f"{h} verdict", res["hypotheses"][h]["verdict"] == verd[h])
lvE = all(verd[h] == "SUPPORTED" for h in ("H1", "H2", "H3"))
v = "THIRD_ORDER_SUPPORTED" if lvE and verd["H4"] == verd["H5"] == "SUPPORTED" else ("LEVEL_E_SUPPORTED" if lvE else "NOT_SUPPORTED")
chk("overall verdict", res["verdict"] == v == man["verdict"])
chk("rows sha256", H(json.dumps(rows, sort_keys=True).encode()) == res["rows_sha256"])
chk("status line", man.get("status_line") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
print(json.dumps({"checks_passed": ok, "failed": bad, "verdict": res["verdict"]}))
sys.exit(1 if bad else 0)
