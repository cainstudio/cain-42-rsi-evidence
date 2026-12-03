#!/usr/bin/env python3
import hashlib,json,statistics,sys
from pathlib import Path
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(ls):
    l=sorted(ls)
    if not l: return "0"*64
    while len(l)>1: l=[sha((l[i]+(l[i+1] if i+1<len(l) else l[i])).encode()) for i in range(0,len(l),2)]
    return l[0]
def main(d):
    d=Path(d); r=json.loads((d/"P5_RUN_REPORT.json").read_text()); m=json.loads((d/"MANIFEST.json").read_text())
    rows=r["rows"]; ok=[("manifest files",all((d/k).exists() and sha((d/k).read_bytes())==v for k,v in m["files"].items())),
                        ("merkle root",merkle(list(m["files"].values()))==(d/"MERKLE_ROOT.txt").read_text().strip())]
    u=[x["delta"] for x in rows if x["arm"]=="UNPAIRED"]; p=[x["delta"] for x in rows if x["arm"]=="PAIRED"]
    ok.append(("H1",(statistics.mean(p)>statistics.mean(u))==r["hypotheses"]["H1_paired_beats_unpaired"]["pass"]))
    ok.append(("H2",(statistics.mean(p)>0)==r["hypotheses"]["H2_paired_l1_passes"]["pass"]))
    ok.append(("verdict",("PAIRED_FIXES_L1" if (statistics.mean(p)>statistics.mean(u) and statistics.mean(p)>0) else "PAIRED_DOES_NOT_FIX_L1")==r["verdict"]))
    ok.append(("means",(round(statistics.mean(u),6),round(statistics.mean(p),6))==(round(r["summary"]["unpaired_mean"],6),round(r["summary"]["paired_mean"],6))))
    ok.append(("arms",sorted({x["arm"] for x in rows})==["PAIRED","UNPAIRED"]))
    ok.append(("status",r["status"]=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"))
    ok.append(("model calls",r["design"]["model_calls"]==0))
    bad=[n for n,g in ok if not g]
    for n,g in ok: print(("PASS " if g else "FAIL ")+n)
    print(f"{len(ok)-len(bad)}/{len(ok)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
