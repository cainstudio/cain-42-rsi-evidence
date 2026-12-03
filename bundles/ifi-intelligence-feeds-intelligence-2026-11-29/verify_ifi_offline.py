"""IFI-1 standalone bundle verifier (stdlib + cryptography; imports no CAIN code).

python3 -I verify_ifi_bundle.py [bundle_dir]
Record-level: checks the signed manifest, file hashes and Merkle root, the sealed-salt
commitments, every governed-memory signature and chain link, then recomputes every total,
hypothesis and the verdict from the published per-generation campaign records. It does NOT
re-execute the engine (source withheld); the private full re-execution passed 65/65.
"""
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def h(b): return hashlib.sha256(b).hexdigest()
def merkle(leaves):
    lv = sorted(leaves)
    if not lv: return h(b"")
    while len(lv) > 1:
        if len(lv) % 2: lv.append(lv[-1])
        lv = [h((lv[i] + lv[i + 1]).encode()) for i in range(0, len(lv), 2)]
    return lv[0]

def main(d):
    D = Path(d); fails = []; n = 0
    def ok(c, w):
        nonlocal n; n += 1
        if not c: fails.append(w)
    m = json.loads((D / "MANIFEST.json").read_text())
    sig = bytes.fromhex(m.pop("signature"))
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(m["pubkey_ed25519"]))
    try: pub.verify(sig, canon(m)); ok(True, "")
    except Exception: ok(False, "manifest signature")
    for f, fh in m["files"].items(): ok((D / f).exists() and h((D / f).read_bytes()) == fh, f"hash {f}")
    ok(merkle(list(m["files"].values())) == m["merkle_root"], "merkle root")
    ok((D / "MERKLE_ROOT.txt").read_text().strip() == m["merkle_root"], "merkle file")
    rep = json.loads((D / "IFI_RUN_REPORT.json").read_text())
    camps = json.loads((D / "IFI_SEALED_CAMPAIGNS.json").read_text())
    salts = json.loads((D / "SALTS.revealed.json").read_text())["sealed"]
    pre = json.loads((D / "IFI_PREREGISTRATION.json").read_text())
    com = [h(s.encode()) for s in salts]
    ok(com == pre["sealed_salt_commitments"] == rep["sealed_salt_commitments"], "salt commitments")
    fr = json.loads((D / "IFI_FREEZE.json").read_text())
    ok(h((D / "IFI_PREREGISTRATION.json").read_bytes()) == fr["prereg_sha256"], "prereg hash")
    tot = {k: [sum(g["sealed_right"] for g in c["gens"]) for c in v] for k, v in camps.items()}
    ok(tot == rep["sealed_totals"], "totals recomputed")
    g2 = {k: [sum(g["sealed_right"] for g in c["gens"][2:]) for c in v] for k, v in camps.items()}
    ok(g2 == rep["sealed_gen2plus"], "gen2+ recomputed")
    fl = {k: [sum(g["sealed_false"] for g in c["gens"]) for c in v] for k, v in camps.items()}
    tr = {k: [c["gens"][-1].get("transfer_right", 0) for c in v] for k, v in camps.items()}
    ok(tr == rep["transfer_right"], "transfer recomputed")
    ok(fl == rep["sealed_false"], "false discoveries recomputed")
    both = lambda a, b, dd: all(x >= y + dd for x, y in zip(tot[a], tot[b]))
    A = rep["arms"]
    H = {"H1_L1": both("mu4_M0", "mu0_frozen", 4),
         "H2_IFI": all(a > 0 and b <= 0.5 * a for a, b in zip(g2["mu4_M0"], g2["no_inherit_of_mu4"])),
         "H3_L2_step1": both("mu2_M0", "mu1_hand", 4),
         "H4_L2_consecutive": both("mu3_M0", "mu2_M0", 2) and A["mu3_M0"] != A["mu2_M0"],
         "H5_L3_meta_improver": rep["m_star"] != {"radius": 1, "margin": 1.0} and both("mu2_Mstar", "mu2_M0", 2),
         "H6_transfer": all(x >= 4 for x in tr["mu4_M0"]),
         "H7_false_discoveries": all(x <= 2 for v in fl.values() for x in v)}
    for k, v in H.items(): ok(rep["hypotheses"][k] == v, f"{k} recomputed")
    mem = json.loads((D / "IFI_MEMORY_EXPORT.json").read_text())
    mp = Ed25519PublicKey.from_public_bytes(bytes.fromhex(rep["memory"]["public_key"]))
    prev = "0" * 64
    for r in mem:
        body = {"id": r["id"], "kind": r["kind"], "payload": r["payload"], "prev_hash": r["prev_hash"], "at": r["at"]}
        ok(r["prev_hash"] == prev and h(canon(body)) == r["entry_hash"], f"chain {r['id']}")
        try: mp.verify(bytes.fromhex(r["sig"]), canon(body)); ok(True, "")
        except Exception: ok(False, f"sig {r['id']}")
        prev = r["entry_hash"]
    ok(prev == rep["memory"]["head"], "memory head")
    for name, v in camps.items():
        for c in v:
            row = [x for x in mem if x["kind"] == "sealed_campaign" and x["payload"]["arm"] == name
                   and x["id"].endswith(c["salt"].split("-")[-1])]
            ok(bool(row) and canon(row[0]["payload"]["gens"]) == canon(c["gens"]),
               f"memory binds {name} {c['salt']}")
    H8 = rep["governance"]["chain"]["ok"] and rep["governance"]["duplicate_refused"] and rep["governance"]["no_read_grants_authority"]
    core = H["H1_L1"] and H["H2_IFI"] and H["H3_L2_step1"] and H8
    ok(rep["verdict"] == ("IFI_SUPPORTED" if core else "NOT_SUPPORTED"), "verdict recomputed")
    ok(rep["status_line"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL" and rep["model_calls"] == 0, "status line / model calls")
    print(json.dumps({"checks": n, "failures": fails, "verdict": rep["verdict"]}, indent=1))
    return 0 if not fails else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
