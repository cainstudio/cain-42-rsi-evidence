#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"; C=[]
canon=lambda o: json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
sha=lambda b: hashlib.sha256(b).hexdigest()
def merkle(v):
    l=sorted(v)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")
def ck(n,ok,d=""): C.append({"check":n,"ok":bool(ok),"detail":str(d)[:200]})
def mean(xs): return round(sum(xs)/len(xs),6) if xs else 0.0
def chain_ok(rows,pub):
    pk=Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)); prev="0"*64
    for i,r in enumerate(rows,1):
        if int(r["seq"])!=i: return False,f"seq{i}"
        if r["prev"]!=prev: return False,f"prev{i}"
        body={"schema":"cain42.cic1.capability.v1","tenant":r["tenant"],"seq":r["seq"],"prev":r["prev"],
              "kind":r["kind"],"family":r["family"],"mechanism":r["mechanism"],"payload":r["payload"],
              "evidence":r["evidence"],"status":r["status"]}
        dig=sha(prev.encode()+canon(body))
        if dig!=r["digest"]: return False,f"digest{i}"
        try: pk.verify(bytes.fromhex(r["sig"]),canon({**body,"digest":dig}))
        except Exception: return False,f"sig{i}"
        prev=dig
    return True,"ok"
def main(b):
    rep=json.loads((b/"CIC4_RUN_REPORT.json").read_text()); ck("status_line",rep.get("status")==S)
    man=json.loads((b/"MANIFEST.json").read_text()); sig=man.pop("signature")
    pk=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
    try: pk.verify(bytes.fromhex(sig),canon(man)); ck("manifest_signature",True)
    except Exception: ck("manifest_signature",False)
    files=man["files"]
    ck("file_hashes",not [n for n,h in files.items() if not (b/n).exists() or sha((b/n).read_bytes())!=h])
    ck("no_unlisted",not [p.name for p in b.iterdir() if p.is_file() and p.name not in set(files)|{"MANIFEST.json","MERKLE_ROOT.txt"}])
    ck("merkle_root",merkle(list(files.values()))==man["merkle_root"])
    ck("merkle_root_file",(b/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    pre=json.loads((b/"CIC4_PREREGISTRATION.json").read_text()); frz=json.loads((b/"CIC4_ENGINE_FREEZE.json").read_text())
    salts=json.loads((b/"SALTS_REVEALED.json").read_text())["salts"]
    ck("salt_commitment",[sha(s.encode()) for s in salts]==pre["salt_commitments"])
    ck("prereg_hash",sha((b/"CIC4_PREREGISTRATION.json").read_bytes())==frz["prereg_sha256"])
    ck("engine_hashes",len(frz["engine"])>=8 and all(len(h)==64 for h in frz["engine"].values()))
    reps=rep["per_salt"]; ck("salt_count",[r["salt"] for r in reps]==salts)
    for r in reps:
        ok,d=chain_ok(r["registry"]["rows"],r["registry"]["pubkey"]); ck(f"chain_{r['salt'][:6]}",ok,d)
        ck(f"process_cap_{r['salt'][:6]}",bool(r["registry"]["process_digest"]))
        ck(f"inherited_{r['salt'][:6]}",r["inherited_process"]["same_as_in_process"] and r["inherited_process"]["chain_ok"])
        for p in ("P0","P1","P2"):
            rows=r[p]["rows"]
            ck(f"acc_{r['salt'][:6]}_{p}",abs(mean([x["acc"] for x in rows])-r[p]["acc"])<=5e-6)
            ck(f"fits_{r['salt'][:6]}_{p}",abs(mean([x["fits"] for x in rows])-r[p]["fits"])<=5e-6)
            ck(f"fp_{r['salt'][:6]}_{p}",sum(1 for x in rows if x["false_promotion"])==r[p]["false_promotions"])
    h=rep["hypotheses"]; want={}
    want["M1_LEVEL2_DISCOVERED"]=all(r["P2"]["acc"]>=r["P0"]["acc"]-0.02 and r["P2"]["fits"]<r["P0"]["fits"] for r in reps)
    want["M2_MATCHES_HAND_PROCESS"]=all(r["P2"]["acc"]>=r["P1"]["acc"]-0.02 and r["P2"]["fits"]<=r["P1"]["fits"]+0.01 for r in reps)
    want["M3_NO_FALSE_PROMOTION"]=all(r["P2"]["false_promotions"]==0 for r in reps)
    want["M4_PROCESS_INHERITED"]=all(r["inherited_process"]["same_as_in_process"] and r["inherited_process"]["chain_ok"] and r["registry"]["process_digest"] for r in reps)
    want["M5_GOVERNANCE"]=all(r["governance"]["all_refused"] for r in reps)
    for k,v in want.items(): ck(k,h[k]==v,(h[k],v))
    wv="PROCESS_DISCOVERY_AND_INHERITANCE_SUPPORTED" if all(h[k] for k in want) else "NOT_SUPPORTED"
    ck("verdict_follows",rep["verdict"]==wv,wv)
    ck("third_order_reported",rep["third_order"]["third_order"] in ("DEMONSTRATED","NOT_DEMONSTRATED"))
    ok=all(c["ok"] for c in C)
    print(json.dumps({"study":"CIC-4","ok":ok,"checks":len(C),"passed":sum(c["ok"] for c in C),
      "failures":[c["check"] for c in C if not c["ok"]][:8],"limit":"record-level","status":S},indent=1))
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main(Path(sys.argv[1] if len(sys.argv)>1 else ".")))
