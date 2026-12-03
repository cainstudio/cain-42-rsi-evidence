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
    rep=json.loads((b/"SAMP1_RUN_REPORT.json").read_text()); ck("status_line",rep.get("status")==S)
    man=json.loads((b/"MANIFEST.json").read_text()); sig=man.pop("signature")
    pk=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"]))
    try: pk.verify(bytes.fromhex(sig),canon(man)); ck("manifest_signature",True)
    except Exception: ck("manifest_signature",False)
    files=man["files"]
    ck("file_hashes",not [n for n,h in files.items() if not (b/n).exists() or sha((b/n).read_bytes())!=h])
    ck("no_unlisted",not [p.name for p in b.iterdir() if p.is_file() and p.name not in set(files)|{"MANIFEST.json","MERKLE_ROOT.txt"}])
    ck("merkle_root",merkle(list(files.values()))==man["merkle_root"])
    ck("merkle_root_file",(b/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    pre=json.loads((b/"SAMP1_PREREGISTRATION.json").read_text()); frz=json.loads((b/"SAMP1_ENGINE_FREEZE.json").read_text())
    salts=json.loads((b/"SALTS_REVEALED.json").read_text())["salts"]
    ck("salt_commitment",[sha(s.encode()) for s in salts]==pre["salt_commitments"])
    ck("prereg_hash",sha((b/"SAMP1_PREREGISTRATION.json").read_bytes())==frz["prereg_sha256"])
    ck("engine_hashes",all(len(h)==64 for h in frz["engine"].values()) and len(frz["engine"])>=3)
    d=rep["details"]; m=d["means"]; h=rep["hypotheses"]; budgets=rep["budgets"]
    for s in salts:
        for n in budgets:
            rows=rep["results"][s]["per_budget"][str(n)]["rows"]
            for a in ("SRM","LINEAR","PARITY3","TREE2","TT3","ORACLE"):
                ck(f"mean_{s[:6]}_{n}_{a}", abs(round(sum(r["score"][a] for r in rows)/len(rows),4)-m[s][str(n)][a])<=1e-4)
    best=lambda s,n: max(m[s][str(n)][a] for a in ("LINEAR","PARITY3","TREE2","TT3"))
    ck("S1",h["S1_saturates_at_320"]==all(best(s,320)>=0.95 for s in salts))
    ck("S2",h["S2_table_fails_at_20"]==all(m[s]["20"]["SRM"]>=m[s]["20"]["TT3"]+0.03 for s in salts))
    ck("S3",h["S3_selection_tracks_best"]==all(m[s][str(n)]["SRM"]>=best(s,n)-0.03 for s in salts for n in budgets))
    ck("S4",h["S4_monotone_gain_for_tt3"]==all(m[s]["320"]["TT3"]>=m[s]["20"]["TT3"] for s in salts))
    ck("S5",h["S5_deterministic"]==all(d["deterministic"][s] for s in salts))
    gate=[k for k in h if k.startswith("S") and k!="S6_external_review"]
    want="SAMPLE_FRONTIER_MAPPED" if all(h[k] for k in gate) else "NOT_SUPPORTED"
    ck("verdict_follows",rep["verdict"]==want,want)
    ok=all(c["ok"] for c in C)
    print(json.dumps({"study":"SAMP-1","ok":ok,"checks":len(C),"passed":sum(c["ok"] for c in C),
      "failures":[c["check"] for c in C if not c["ok"]][:5],"limit":"record-level","status":S},indent=1))
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main(Path(sys.argv[1] if len(sys.argv)>1 else ".")))
