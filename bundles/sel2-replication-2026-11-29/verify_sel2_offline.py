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
def ck(n,ok,d=""): C.append({"check":n,"ok":bool(ok),"detail":d})
def main(b):
    rep=json.loads((b/"SEL2_RUN_REPORT.json").read_text()); ck("status_line",rep.get("status")==S)
    man=json.loads((b/"MANIFEST.json").read_text()); sig=man.pop("signature")
    pk=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
    try: pk.verify(bytes.fromhex(sig),canon(man)); ck("manifest_signature",True)
    except Exception: ck("manifest_signature",False)
    files=man["files"]
    ck("file_hashes",not [n for n,h in files.items() if not (b/n).exists() or sha((b/n).read_bytes())!=h])
    ck("no_unlisted",not [p.name for p in b.iterdir() if p.is_file() and p.name not in set(files)|{"MANIFEST.json","MERKLE_ROOT.txt"}])
    ck("merkle_root",merkle(list(files.values()))==man["merkle_root"])
    ck("merkle_root_file",(b/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    pre=json.loads((b/"SEL2_PREREGISTRATION.json").read_text()); frz=json.loads((b/"SEL2_ENGINE_FREEZE.json").read_text())
    salts=json.loads((b/"SALTS_REVEALED.json").read_text())["salts"]
    ck("salt_commitment",[sha(s.encode()) for s in salts]==pre["salt_commitments"])
    ck("prereg_hash",sha((b/"SEL2_PREREGISTRATION.json").read_bytes())==frz["prereg_sha256"])
    ck("engine_hashes",all(len(h)==64 for h in frz["engine"].values()) and len(frz["engine"])>=3)
    d=rep["details"]; h=rep["hypotheses"]; d3=d["depth3"]
    def mean(s,pol):
        v=[r["score"][pol] for r in rep["results"][s]["rows"] if r["depth"]==3]
        return round(sum(v)/len(v),4)
    ck("depth3_recomputes",all(abs(mean(s,p)-d3[s][p])<=1e-4 for s in salts for p in d3[s]))
    real=("FIRST40","ALL160","MARGIN","PAIRED")
    ck("R1",h["R1_little_headroom"]==all(d3[s]["ORACLE"]-max(d3[s][p] for p in real)<=0.03 for s in salts))
    ck("R2",h["R2_no_harm"]==all(min(d3[s][p] for p in real)>=d3[s]["FIXED_TREE2"]-0.02 for s in salts))
    ck("R3",h["R3_margin_not_worse"]==all(d3[s]["MARGIN"]>=d3[s]["FIRST40"]-0.01 and d3[s]["MARGIN"]>=d3[s]["ALL160"]-0.02 for s in salts))
    ck("R4",h["R4_deterministic"]==all(d["deterministic"][s] for s in salts))
    want="REPLICATION_CONFIRMED" if all(h.values()) else "NOT_CONFIRMED"
    ck("verdict_follows",rep["verdict"]==want,want); ck("two_salts",len(rep["results"])==2)
    ok=all(c["ok"] for c in C)
    print(json.dumps({"study":"SEL-2","ok":ok,"checks":len(C),"passed":sum(c["ok"] for c in C),
        "failures":[c["check"] for c in C if not c["ok"]],"limit":"record-level","status":S},indent=1))
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main(Path(sys.argv[1] if len(sys.argv)>1 else ".")))
