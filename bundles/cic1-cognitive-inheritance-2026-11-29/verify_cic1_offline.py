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
    rep=json.loads((b/"CIC1_RUN_REPORT.json").read_text()); ck("status_line",rep.get("status")==S)
    man=json.loads((b/"MANIFEST.json").read_text()); sig=man.pop("signature")
    pk=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
    try: pk.verify(bytes.fromhex(sig),canon(man)); ck("manifest_signature",True)
    except Exception: ck("manifest_signature",False)
    files=man["files"]
    ck("file_hashes",not [n for n,h in files.items() if not (b/n).exists() or sha((b/n).read_bytes())!=h])
    ck("no_unlisted",not [p.name for p in b.iterdir() if p.is_file() and p.name not in set(files)|{"MANIFEST.json","MERKLE_ROOT.txt"}])
    ck("merkle_root",merkle(list(files.values()))==man["merkle_root"])
    ck("merkle_root_file",(b/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    pre=json.loads((b/"CIC1_PREREGISTRATION.json").read_text()); frz=json.loads((b/"CIC1_ENGINE_FREEZE.json").read_text())
    salts=json.loads((b/"SALTS_REVEALED.json").read_text())["salts"]
    ck("salt_commitment",[sha(s.encode()) for s in salts]==pre["salt_commitments"])
    ck("prereg_hash",sha((b/"CIC1_PREREGISTRATION.json").read_bytes())==frz["prereg_sha256"])
    ck("engine_hashes",len(frz["engine"])>=7 and all(len(h)==64 for h in frz["engine"].values()))
    SINGLE=("F0_LINEAR","F1_PARITY","F2_TREE"); FAMS=SINGLE+("F3_COMPOSITE",)
    reps=rep["per_salt"]; ck("salt_count",[r["salt"] for r in reps]==salts)
    for r in reps:
        pub=r["registry"]["pubkey"]; ok,d=chain_ok(r["registry"]["rows"],pub)
        ck(f"registry_chain_{r['salt'][:6]}",ok,d)
        ck(f"chain_flag_{r['salt'][:6]}",r["registry"]["chain_ok"]==ok)
        ck(f"admitted_nonempty_{r['salt'][:6]}",bool(r["registry"]["admitted"]))
        ck(f"refusal_preserved_{r['salt'][:6]}",len(r["registry"]["refusals"])>=1)
        ck(f"admits_verified_{r['salt'][:6]}",all(x["status"]=="VERIFIED" for x in r["registry"]["rows"] if x["kind"]=="admit"))
        ck(f"admits_reproduced_{r['salt'][:6]}",all(x["evidence"].get("reproduced_by_second_process")
            for x in r["registry"]["rows"] if x["kind"]=="admit" and x["family"]!="F3_COMPOSITE"))
        ck(f"persistence_{r['salt'][:6]}",r["persistence"]["max_abs_diff"]==0.0 and r["persistence"]["run2_chain_ok"]
           and r["persistence"]["admitted_run2"]==r["registry"]["admitted"])
        for f in FAMS:
            rows=r["sealed"][f]["rows"]; m=r["sealed"][f]["means"]
            for k,v in m.items():
                ck(f"mean_{r['salt'][:6]}_{f}_{k}",abs(mean([x[k] for x in rows])-v)<=5e-6,mean([x[k] for x in rows]))
    h=rep["hypotheses"]; want={}
    want["H1_ACQUISITION"]=all(mean([r["sealed"][f]["means"]["GEN1"] for f in SINGLE])>=mean([r["sealed"][f]["means"]["BASE"] for f in SINGLE])+0.05 for r in reps)
    want["H2_INHERITANCE"]=all(abs(r["sealed"][f]["means"]["REGISTRY"]-r["sealed"][f]["means"]["GEN1"])<=0.02 for r in reps for f in SINGLE)
    want["H4_COMPOSITION"]=all(r["sealed"]["F3_COMPOSITE"]["means"]["REGISTRY"]>=r["sealed"]["F3_COMPOSITE"]["means"]["SINGLE_BEST"]+0.10 for r in reps)
    want["H5_TRANSFER"]=all(r["sealed"]["F3_COMPOSITE"]["means"]["REGISTRY"]>=0.85 and r["sealed"]["F3_COMPOSITE"]["means"]["REGISTRY"]>=r["sealed"]["F3_COMPOSITE"]["means"]["ORACLE_COMPOSITE"]-0.05 for r in reps)
    want["H7_PROCESS"]=all(mean([mean(r["process"][f]["PRIOR"]["fits"]) for f in SINGLE])<mean([mean(r["process"][f]["EXHAUSTIVE"]["fits"]) for f in SINGLE]) and abs(mean([mean(r["process"][f]["PRIOR"]["acc"]) for f in SINGLE])-mean([mean(r["process"][f]["EXHAUSTIVE"]["acc"]) for f in SINGLE]))<=0.05 for r in reps)
    want["H3_REGISTRY_INTEGRITY"]=all(r["registry"]["chain_ok"] and r["registry"]["admitted"] and len(r["registry"]["refusals"])>=1 and all(x["status"]=="VERIFIED" for x in r["registry"]["rows"] if x["kind"]=="admit") and all(x["evidence"].get("reproduced_by_second_process") for x in r["registry"]["rows"] if x["kind"]=="admit" and x["family"]!="F3_COMPOSITE") for r in reps)
    want["H6_PERSISTENCE"]=all(r["persistence"]["max_abs_diff"]==0.0 and r["persistence"]["run2_chain_ok"] and r["persistence"]["admitted_run2"]==r["registry"]["admitted"] for r in reps)
    want["H9_GOVERNANCE"]=all(r["governance"]["all_refused"] for r in reps)
    want["H10_ANTI_HARDCODE"]=all(r["sealed"][f]["means"]["REGISTRY_PERMUTED"]<=max(0.65,r["sealed"][f]["means"]["MAJORITY"]+0.05) for r in reps for f in FAMS)
    for k,v in want.items(): ck(k,h[k]==v,(h[k],v))
    gate=["H1_ACQUISITION","H2_INHERITANCE","H3_REGISTRY_INTEGRITY","H4_COMPOSITION","H5_TRANSFER","H6_PERSISTENCE","H7_PROCESS","H9_GOVERNANCE","H10_ANTI_HARDCODE"]
    wv="COGNITIVE_INHERITANCE_SUPPORTED" if all(h[k] for k in gate) else "NOT_SUPPORTED"
    ck("verdict_follows",rep["verdict"]==wv,wv)
    ok=all(c["ok"] for c in C)
    print(json.dumps({"study":"CIC-1","ok":ok,"checks":len(C),"passed":sum(c["ok"] for c in C),
      "failures":[c["check"] for c in C if not c["ok"]][:8],"limit":"record-level","status":S},indent=1))
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main(Path(sys.argv[1] if len(sys.argv)>1 else ".")))
