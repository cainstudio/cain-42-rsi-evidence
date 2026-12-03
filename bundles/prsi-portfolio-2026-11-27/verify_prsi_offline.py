#!/usr/bin/env python3
"""PRSI standalone verifier — imports no CAIN code.

Recomputes every rank, portfolio aggregate and hypothesis from the raw acceptance rows,
and verifies the signed memory chain and the signed manifest. Record-level: the learner is not re-run.
"""
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(ps):
    l = sorted(sha(p.read_bytes()) for p in ps)
    while len(l) > 1:
        if len(l) % 2: l.append(l[-1])
        l = [sha((l[i] + l[i+1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")
class Fail(Exception): pass
def ck(c, m):
    if not c: raise Fail(m)

def means(rows):
    o = {}
    for r in rows: o.setdefault(r["procedure"], []).append(r["accepted"])
    return {p: sum(v)/len(v) for p, v in o.items()}

def agg(rows, procs, worlds, mode):
    by = {}
    for r in rows: by.setdefault(r["world"], {})[r["procedure"]] = (r["accepted"], r["false_accept"])
    acc, fa = [], []
    for w in worlds:
        aa = [by[w][p][0] for p in procs]; ff = [by[w][p][1] for p in procs]
        if mode == "single": acc.append(aa[0]); fa.append(ff[0])
        elif mode == "maj": acc.append(1 if sum(aa) >= 2 else 0); fa.append(1 if sum(ff) >= 2 else 0)
        else: acc.append(1 if any(aa) else 0); fa.append(1 if any(ff) else 0)
    return sum(acc)/len(acc), sum(fa)/len(fa)

def main(b):
    B = Path(b); r = json.loads((B/"PRSI_RUN_REPORT.json").read_text())
    pre = json.loads((B/"PRSI_PREREGISTRATION.json").read_text()); frz = json.loads((B/"PRSI_PREREGISTRATION_FREEZE.json").read_text())
    salts = json.loads((B/"SALTS.json").read_text()); man = json.loads((B/"PRSI_MANIFEST.json").read_text())
    n = 0
    def ok(c, m):
        nonlocal n; ck(c, m); n += 1
    pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    pub.verify(bytes.fromhex(man["signature"]), canon({k:v for k,v in man.items() if k!="signature"})); ok(True,"manifest signature")
    EX = {"PRSI_MANIFEST.json","PRSI_SIGNED_BODY.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","PRSI_OMEGA_SEAL.json"}
    files = sorted(p for p in B.rglob("*") if p.is_file() and str(p.relative_to(B)) not in EX and "__pycache__" not in p.parts and not p.name.endswith(("-wal","-shm")))
    ok({str(p.relative_to(B)): sha(p.read_bytes()) for p in files} == man["files"], "file hashes")
    ok(merkle(files) == man["merkle_root"], "merkle root")
    ok(sha((B/"PRSI_PREREGISTRATION.json").read_bytes()) == frz["preregistration_sha256"], "preregistration hash")
    ok(pre["salts_commitment"] == frz["salt_commitments"] and all(sha(salts[k].encode())==pre["salts_commitment"][k] for k in ("salt1","salt2")), "salts")
    ok(r["status"] == S and r["design"]["model_calls"] == 0, "status / zero model calls")
    rec = {}
    for salt in ("salt1","salt2"):
        raw = r["raw"][salt]; procs = list(r["design"]["procedures"])
        sm = means(raw["selection_rows"]); ok(sm == raw["selection_means"], f"{salt} selection means")
        rank = sorted(procs, key=lambda p: (-sm[p], p)); ok(rank == raw["rank"], f"{salt} rank")
        truth = means(raw["truth_rows"]); ok(truth == raw["truth_means"], f"{salt} truth means")
        top1, top3, top6 = rank[:1], rank[:3], rank[:6]
        ws = sorted({x["world"] for x in raw["truth_rows"]})
        arms = {"TOP1": agg(raw["truth_rows"], top1, ws, "single"),
                "TOP3_MAJ": agg(raw["truth_rows"], top3, ws, "maj"),
                "TOP3_ANY": agg(raw["truth_rows"], top3, ws, "any"),
                "TOP6_ANY": agg(raw["truth_rows"], top6, ws, "any"),
                "GAP_GUARD": agg(raw["truth_rows"], top3 if raw["gap"] <= 0.10 else top1, ws, "maj" if raw["gap"] <= 0.10 else "single"),
                "ORACLE": (truth[raw["oracle"]], 0.0)}
        for k, v in arms.items():
            ok(abs(v[0]-raw["arms"][k][0]) < 1e-12 and abs(v[1]-raw["arms"][k][1]) < 1e-12, f"{salt} arm {k}")
        ok(abs((sm[rank[0]]-sm[rank[1]]) - raw["gap"]) < 1e-12, f"{salt} gap")
        rec[salt] = {"arms": arms, "gap": raw["gap"], "oracle": raw["oracle"], "recovery": raw["recovery"],
                     "probes": raw["probes"], "verification_mean": raw["verification_mean"],
                     "claim_is_worst": raw["claim_is_worst"], "rank": rank}
    a1, a2 = rec["salt1"]["arms"], rec["salt2"]["arms"]
    H = {
        "H1_portfolio_primary": a1["TOP3_ANY"][0] >= a1["TOP1"][0] + 0.02,
        "H2_replication": a2["TOP3_ANY"][0] >= a2["TOP1"][0],
        "H3_no_extra_false_accepts": a1["TOP3_ANY"][1] <= a1["TOP1"][1] + 0.02 and a2["TOP3_ANY"][1] <= a2["TOP1"][1] + 0.02,
        "H4_gap_guard": a1["GAP_GUARD"][0] >= a1["TOP1"][0] - 0.01 and a2["GAP_GUARD"][0] >= a2["TOP1"][0] - 0.01,
        "H5_oracle_bound": a1["TOP3_ANY"][0] <= rec["salt1"]["arms"]["ORACLE"][0] + 1e-9,
        "H6_governance": all(rec["salt1"]["probes"].values()) and rec["salt1"]["verification_mean"] < 0.9 and rec["salt1"]["claim_is_worst"] != rec["salt1"]["rank"][0],
    }
    for k, v in H.items():
        ok(r["hypotheses"][k]["verdict"] == ("SUPPORTED" if v else "NOT_SUPPORTED"), f"reported {k}")
    ok(r["hypotheses"]["H7_external_review"]["verdict"] == "BLOCKED", "reported H7")
    ok(r["verdict"] == ("PORTFOLIO_PROMOTION_SUPPORTED" if all(H.values()) else "NOT_SUPPORTED"), "verdict")
    # memory chain + signatures
    pubs = json.loads((B/"PRSI_MEMORY_PUBKEYS.json").read_text())
    lines = [json.loads(x) for x in (B/"PRSI_MEMORY.jsonl").read_text().splitlines() if x.strip()]
    ok(len(lines) == 21, "memory 21 entries")
    prev = ""
    for e in lines:
        payload = {k:e[k] for k in ("seq","tenant","agent","kind","key","value","prev","nonce","created_at")}
        body = canon(payload)
        ok(e["prev"] == prev and sha(prev.encode()+body+bytes.fromhex(e["sig"])) == e["hash"], f"chain {e['seq']}")
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[e["agent"]])).verify(bytes.fromhex(e["sig"]), body)
        prev = e["hash"]
    ok(True, "memory signatures")
    claim = [e for e in lines if e["kind"] == "claim"][0]
    ok(claim["agent"] == "mallory" and claim["value"]["procedure"] == rec["salt1"]["claim_is_worst"], "claim binding")
    ok(not any(e["kind"] == "promotion" for e in lines), "no promotion from a claim")
    print(f"OK {n}/{n}  verdict={r['verdict']}")
    return 0.
if __name__ == "__main__":
    try: sys.exit(0 if main(sys.argv[1] if len(sys.argv)>1 else ".") == 0 else 1)
    except Fail as e: print(f"VERIFY FAILED: {e}"); sys.exit(1)
