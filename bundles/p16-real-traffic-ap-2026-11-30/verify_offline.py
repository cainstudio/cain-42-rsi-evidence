#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(ls):
    l=sorted(ls)
    while len(l)>1: l=[sha((l[i]+(l[i+1] if i+1<len(l) else l[i])).encode()) for i in range(0,len(l),2)]
    return l[0] if l else "0"*64
def ap(s,y):
    p=sorted(zip(s,y),key=lambda z:-z[0]); P=sum(y)
    if not P: return 0.0
    tp=fp=0;prev=0.0;a=0.0
    for _,yy in p:
        if yy: tp+=1
        else: fp+=1
        r=tp/P
        if tp+fp: a+=(r-prev)*(tp/(tp+fp))
        prev=r
    return a
def main(d):
    d=Path(d); r=json.loads((d/"REPORT.json").read_text()); m=json.loads((d/"MANIFEST.json").read_text())
    s=json.loads((d/"SAMPLE.json").read_text())
    ok=[("manifest",all((d/k).exists() and sha((d/k).read_bytes())==v for k,v in m["files"].items())),
        ("merkle",merkle(list(m["files"].values()))==(d/"MERKLE_ROOT.txt").read_text().strip()),
        ("sample digest",sha((d/"SAMPLE.json").read_bytes())==r["sample_sha256"])]
    sc=[sum(row["f"]) for row in s["rows"]]; ys=[row["y"] for row in s["rows"]]
    got=round(ap(sc,ys),6)
    ok.append(("AP recomputed",abs(got-r["ap_sample"])<1e-6))
    ok.append(("status",r["status"]=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"))
    bad=[n for n,g in ok if not g]
    for n,g in ok: print(("PASS " if g else "FAIL ")+n)
    print(f"{len(ok)-len(bad)}/{len(ok)} checks passed - {r['study']} AP {got:.4f} n {len(ys)}")
    return 0 if not bad else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
