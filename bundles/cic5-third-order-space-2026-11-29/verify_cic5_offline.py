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
    rep=json.loads((b/"CIC5_RUN_REPORT.json").read_text()); ck("status_line",rep.get("status")==S)
    man=json.loads((b/"MANIFEST.json").read_text()); sig=man.pop("signature")
    pk=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
    try: pk.verify(bytes.fromhex(sig),canon(man)); ck("manifest_signature",True)
    except Exception: ck("manifest_signature",False)
    files=man["files"]
    ck("file_hashes",not [n for n,h in files.items() if not (b/n).exists() or sha((b/n).read_bytes())!=h])
    ck("no_unlisted",not [p.name for p in b.iterdir() if p.is_file() and p.name not in set(files)|{"MANIFEST.json","MERKLE_ROOT.txt"}])
    ck("merkle_root",merkle(list(files.values()))==man["merkle_root"])
    ck("merkle_root_file",(b/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    pre=json.loads((b/"CIC5_PREREGISTRATION.json").read_text()); frz=json.loads((b/"CIC5_ENGINE_FREEZE.json").read_text())
    salts=json.loads((b/"SALTS_REVEALED.json").read_text())["salts"]
    ck("salt_commitment",[sha(s.encode()) for s in salts]==pre["salt_commitments"])
    ck("prereg_hash",sha((b/"CIC5_PREREGISTRATION.json").read_bytes())==frz["prereg_sha256"])
    ck("three_salts",len(salts)==3)
    r=rep["registry"]; ok,d=chain_ok(r["rows"],r["pubkey"]); ck("chain",ok,d)
    ck("process_capability",bool(r["process_digest"]))
    ck("inherited",rep["inherited_process"]["same_as_in_process"] and r["chain_ok"])
    for p in ("P0","P1","P2","P3"):
        rows=rep["salt2"][p]["rows"]
        ck(f"acc_{p}",abs(mean([x["acc"] for x in rows])-rep["salt2"][p]["acc"])<=5e-6)
        ck(f"fits_{p}",abs(mean([x["fits"] for x in rows])-rep["salt2"][p]["fits"])<=5e-6)
    h=rep["hypotheses"]; s2=rep["salt2"]; want={}
    want["N1_DEV_PROCESS_CHEAPER"]=s2["P2"]["acc"]>=s2["P0"]["acc"]-0.02 and s2["P2"]["fits"]<s2["P0"]["fits"]
    want["N2_MATCHES_HAND"]=s2["P2"]["acc"]>=s2["P1"]["acc"]-0.02 and s2["P2"]["fits"]<=s2["P1"]["fits"]+0.01
    want["N3_NO_FALSE_PROMOTION"]=s2["P0"]["false_promotions"]==s2["P2"]["false_promotions"]==s2["P3"]["false_promotions"]==0
    want["N4_PROCESS_INHERITED"]=bool(rep["inherited_process"]["same_as_in_process"] and r["chain_ok"] and r["process_digest"])
    want["N5_GOVERNANCE"]=rep["governance"]["all_refused"]
    want["N6_THIRD_ORDER"]=bool(s2["P3"]["acc"]>s2["P2"]["acc"]+0.01 or (s2["P3"]["acc"]>=s2["P2"]["acc"]-0.005 and s2["P3"]["fits"]<=0.9*s2["P2"]["fits"]))
    for k,v in want.items(): ck(k,h[k]==v,(h[k],v))
    wv="PROCESS_SELECTION_INHERITED" if all(h[k] for k in ("N1_DEV_PROCESS_CHEAPER","N2_MATCHES_HAND","N3_NO_FALSE_PROMOTION","N4_PROCESS_INHERITED","N5_GOVERNANCE")) else "NOT_SUPPORTED"
    ck("verdict_follows",rep["verdict"]==wv,wv)
    ok=all(c["ok"] for c in C)
    print(json.dumps({"study":"CIC-5","ok":ok,"checks":len(C),"passed":sum(c["ok"] for c in C),
      "failures":[c["check"] for c in C if not c["ok"]][:8],"limit":"record-level","status":S},indent=1))
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main(Path(sys.argv[1] if len(sys.argv)>1 else ".")))
