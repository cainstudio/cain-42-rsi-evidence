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
    rep=json.loads((b/"CLASSEL_RUN_REPORT.json").read_text()); ck("status_line",rep.get("status")==S)
    man=json.loads((b/"MANIFEST.json").read_text()); sig=man.pop("signature")
    pk=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
    try: pk.verify(bytes.fromhex(sig),canon(man)); ck("manifest_signature",True)
    except Exception: ck("manifest_signature",False)
    files=man["files"]
    ck("file_hashes",not [n for n,h in files.items() if not (b/n).exists() or sha((b/n).read_bytes())!=h])
    ck("no_unlisted",not [p.name for p in b.iterdir() if p.is_file() and p.name not in set(files)|{"MANIFEST.json","MERKLE_ROOT.txt"}])
    ck("merkle_root",merkle(list(files.values()))==man["merkle_root"])
    ck("merkle_root_file",(b/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    pre=json.loads((b/"CLASSEL_PREREGISTRATION.json").read_text()); frz=json.loads((b/"CLASSEL_ENGINE_FREEZE.json").read_text())
    salts=json.loads((b/"SALTS_REVEALED.json").read_text())["salts"]
    ck("salt_commitment",[sha(s.encode()) for s in salts]==pre["salt_commitments"])
    ck("prereg_hash",sha((b/"CLASSEL_PREREGISTRATION.json").read_bytes())==frz["prereg_sha256"])
    ck("engine_hashes",all(len(h)==64 for h in frz["engine"].values()) and len(frz["engine"])>=3)
    h=rep["hypotheses"]; d=rep["details"]; m=d["means"]
    for arm in ("SRM","ALWAYS_LINEAR","ALWAYS_TREE2","ALWAYS_TT3","ORACLE"):
        ck("mean_"+arm, all(abs(round(sum(r["score"][arm] for r in rep["results"][s]["rows"])/18,4)-m[s][arm])<=1e-4 for s in salts))
    ck("E1",h["E1_class_selected"]==all(d["selected_correct"][s]>=0.80 for s in salts))
    ck("E2",h["E2_within_oracle"]==all(m[s]["ORACLE"]-m[s]["SRM"]<=0.03 for s in salts))
    ck("E3",h["E3_beats_fixed_tree"]==all(m[s]["SRM"]>=m[s]["ALWAYS_TREE2"]+0.05 for s in salts))
    ck("E4",h["E4_no_truth_table_overfit"]==all(m[s]["SRM"]>=m[s]["ALWAYS_TT3"]+0.02 for s in salts))
    ck("E5",h["E5_deterministic"]==all(d["deterministic"][s] for s in salts))
    gate=[k for k in h if k.startswith("E") and k!="E6_external_review"]
    want="CLASS_SELECTION_SUPPORTED" if all(h[k] for k in gate) else "NOT_SUPPORTED"
    ck("verdict_follows",rep["verdict"]==want,want)
    ok=all(c["ok"] for c in C)
    print(json.dumps({"study":"CLASSEL","ok":ok,"checks":len(C),"passed":sum(c["ok"] for c in C),
      "failures":[c["check"] for c in C if not c["ok"]],"limit":"record-level","status":S},indent=1))
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main(Path(sys.argv[1] if len(sys.argv)>1 else ".")))
