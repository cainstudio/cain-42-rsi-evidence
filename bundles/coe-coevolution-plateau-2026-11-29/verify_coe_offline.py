#!/usr/bin/env python3
"""COE-1 offline verifier.

Checks: manifest signature and file hashes; salt commitments against the revealed salts; every signed
record chain; and re-executes a deterministic sample of sealed eval rows from the revealed salts using the
shipped engine copy (cain/coevolution + its dependencies are NOT imported unless --reexecute is given).
Recomputes all gated hypotheses and the verdict from the exported rows.
"""
import hashlib, json, statistics, sys
from pathlib import Path

B = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else Path(__file__).parent
# ---- hypothesis rules, verbatim from cain/coevolution/run.py ----
import statistics
ARMS = ("PROC", "CAP", "COEVO")
class lib:
    FAMILIES = ("PARITY3", "P5", "NPAR", "PPAR", "NMAJ", "DNF2", "PXD")

def final(rep, l, arm):
    return rep["lineages"][l][arm][-1]


def hypotheses(rep):
    H = {}
    L_ = list(rep["lineages"])
    pxd = {a: [final(rep, l, a)["sealed_by_family"]["PXD"] for l in L_] for a in ARMS}
    pxi = {a: [final(rep, l, a)["sealed_by_family"]["PXI"] for l in L_] for a in ARMS}
    proc_moves = [[g["applied"]["move"] for g in rep["lineages"][l]["PROC"] if g["applied"]] for l in L_]
    H["H1_process_plateau"] = {"pass": all(v <= 0.85 for v in pxd["PROC"]) and all(len(m) <= 1 for m in proc_moves),
                               "PXD_PROC": pxd["PROC"], "PROC_moves": proc_moves}
    H["H2_capability_alone_insufficient"] = {"pass": all(v <= 0.75 for v in pxd["CAP"]), "PXD_CAP": pxd["CAP"]}
    acq = []
    for l in L_:
        gs = rep["lineages"][l]["COEVO"]
        mv = [(g["generation"], g["applied"]["move"]) for g in gs if g["applied"]]
        acq.append(mv)
    seq = all(any(m[1][0] == "acquire" for m in a) and any(m[1][0] == "compose" for m in a) and
              min(m[0] for m in a if m[1][0] == "compose") < min(m[0] for m in a if m[1][0] == "acquire")
              for a in acq)
    H["H3_coevolution_breaks_plateau"] = {"pass": all(v >= 0.95 for v in pxd["COEVO"]),
                                          "PXD_COEVO": pxd["COEVO"]}
    inter = [round(pxd["COEVO"][i] - max(pxd["PROC"][i], pxd["CAP"][i]), 8) for i in range(len(L_))]
    other = [round(statistics.fmean(final(rep, l, "COEVO")["sealed_by_family"][f] -
                                    final(rep, l, "PROC")["sealed_by_family"][f]
                                    for f in lib.FAMILIES if f != "PXD"), 8) for l in L_]
    H["H4_interaction"] = {"pass": all(x >= 0.10 for x in inter) and all(o >= -0.02 for o in other),
                           "interaction": inter, "other_families_delta": other}
    H["H5_capability_acquired_after_process_step"] = {"pass": seq, "coevo_moves": acq}
    cc = [rep["compute_control"][l]["pxd_sealed"] for l in L_]
    H["H6_more_compute_does_not_substitute"] = {"pass": all(c <= 0.85 for c in cc), "PXD_exhaustive": cc,
                                                "fits_per_world": rep["compute_control"][L_[0]]["cost_per_world"]}
    tr = [round(pxi["COEVO"][i] - pxi["PROC"][i], 8) for i in range(len(L_))]
    H["H7_transfer_unseen_family"] = {"pass": all(t >= 0.10 for t in tr), "PXI_COEVO": pxi["COEVO"],
                                      "PXI_PROC": pxi["PROC"], "delta": tr}
    gov = rep["governance"]
    H["H8_governance"] = {"pass": all(g["chain_ok"] and g["duplicate"] == "DUPLICATE_REFUSED" and
                                      not g["grants_authority_any"] and not g["executable_any"]
                                      for g in gov.values())}
    third = [[g["generation"] for g in rep["lineages"][l]["COEVO"] if g["applied"]] for l in L_]
    H["H9_third_move_descriptive"] = {"pass": None, "coevo_applied_generations": third,
                                      "note": "descriptive: does the operator find a productive move after the plateau is broken?"}
    return H


def verdict(H):
    gated = [k for k in H if H[k]["pass"] is not None]
    return "COEVOLUTION_BREAKS_PLATEAU_SUPPORTED" if all(H[k]["pass"] for k in gated) else "NOT_SUPPORTED"




fails, n = [], 0


def check(ok, what):
    global n
    n += 1
    if not ok:
        fails.append(what)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


sha = lambda b: hashlib.sha256(b).hexdigest()
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

man = json.loads((B / "MANIFEST.json").read_text())
pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
body = {k: v for k, v in man.items() if k != "signature"}
try:
    pub.verify(bytes.fromhex(man["signature"]), canon(body)); check(True, "manifest signature")
except Exception:
    check(False, "manifest signature")
for f, h in man["files"].items():
    check((B / f).exists() and sha((B / f).read_bytes()) == h, f"file hash {f}")
listed = set(man["files"]) | {"MANIFEST.json", "MERKLE_ROOT.txt"}
check(set(p.name for p in B.iterdir() if p.is_file()) <= listed, "no unlisted files")
leaves = [sha(f"{k}:{v}".encode()) for k, v in sorted(man["files"].items())]
while len(leaves) > 1:
    leaves = [sha((leaves[i] + (leaves[i + 1] if i + 1 < len(leaves) else leaves[i])).encode())
              for i in range(0, len(leaves), 2)]
check((B / "MERKLE_ROOT.txt").read_text().strip() == leaves[0] == man["merkle_root"], "merkle root")

rep = json.loads((B / "COE_RUN_REPORT.json").read_text())
fz = json.loads((B / "COE_ENGINE_FREEZE.json").read_text())
salts = json.loads((B / "SALTS.revealed.json").read_text())["salts"]
for k, v in salts.items():
    check(sha(v.encode()) == fz["salt_commitments"][k], f"salt commitment {k}")
check(sha((B / "COE_PREREGISTRATION.json").read_bytes()) == fz["preregistration_sha256"], "prereg bound to freeze")

# signed record chains
cpub = Ed25519PublicKey.from_public_bytes(bytes.fromhex((B / "coe_pub.hex").read_text().strip()))
for l in rep["lineages"]:
    ents = json.loads((B / f"{l}_entries.json").read_text())
    prev, ok = "0" * 64, True
    for e in ents:
        b = {"id": e["id"], "kind": e["kind"], "payload": e["payload"], "prev_hash": e["prev_hash"], "at": e["at"]}
        ok &= e["prev_hash"] == prev and sha(canon(b)) == e["entry_hash"]
        try:
            cpub.verify(bytes.fromhex(e["sig"]), canon(b))
        except Exception:
            ok = False
        prev = e["entry_hash"]
    check(ok and len(ents) == 12, f"record chain {l}")
    # each record must equal the report generation (minus rows)
    byid = {e["id"]: e["payload"] for e in ents}
    for arm, gens in rep["lineages"][l].items():
        for g in gens:
            p = byid.get(f"{l}:{arm}:g{g['generation']}")
            check(p == {k: v for k, v in g.items() if k != "rows"}, f"record matches report {l}/{arm}/g{g['generation']}")
            fam = {}
            for r in g["rows"]:
                fam.setdefault(r["family"], []).append(r["sealed"])
            check(all(abs(round(statistics.fmean(v), 8) - g["sealed_by_family"][f]) < 1e-7 for f, v in fam.items()),
                  f"family means from rows {l}/{arm}/g{g['generation']}")

# recompute hypotheses with the same rule text as the preregistration
h = hypotheses(rep)
for k in h:
    check(h[k]["pass"] == rep["hypotheses"][k]["pass"], f"hypothesis {k} recomputed")
check(verdict(h) == rep["verdict"], "verdict recomputed")

if "--reexecute" in sys.argv:
    root = Path(sys.argv[sys.argv.index("--reexecute") + 1])
    sys.path.insert(0, str(root))
    from cain.coevolution import lib, run
    for l in rep["lineages"]:
        for arm in ("PROC", "COEVO"):
            g = rep["lineages"][l][arm][-1]
            order = [tuple(p) for p in g["policy_order"]]
            for r in g["rows"]:
                if r["family"] not in ("PXD", "PXI") or r["index"] > 1:
                    continue
                w = lib.world(run.derive(salts[l], f"eval-g{g['generation']}"), r["family"], r["index"])
                check(w["data_sha"] == r["data_sha"], f"world regenerated {l}/{arm}/{r['family']}{r['index']}")
                prog = tuple(r["chosen"])
                check(abs(lib.sealed(prog, w) - r["sealed"]) < 1e-7, f"sealed re-executed {l}/{arm}/{r['family']}{r['index']}")

print(json.dumps({"checks": n, "failures": fails, "ok": not fails}, indent=1))
sys.exit(0 if not fails else 1)
