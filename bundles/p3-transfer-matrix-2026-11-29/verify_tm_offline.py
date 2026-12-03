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
    d=Path(d); r=json.loads((d/"TM_RUN_REPORT.json").read_text()); m=json.loads((d/"MANIFEST.json").read_text())
    ok=[("manifest files",all((d/k).exists() and sha((d/k).read_bytes())==v for k,v in m["files"].items())),
        ("merkle root",merkle(list(m["files"].values()))==(d/"MERKLE_ROOT.txt").read_text().strip())]
    rows=r["rows"]; w=[x["delta"] for x in rows if x["source"]==x["target"]]; c=[x["delta"] for x in rows if x["source"]!=x["target"]]
    ok.append(("H1 recomputed",(statistics.mean(w)>0)==r["hypotheses"]["H1_within_type_positive"]["pass"]))
    ok.append(("H2 recomputed",(statistics.mean(c)>=0)==r["hypotheses"]["H2_cross_type_non_negative"]["pass"]))
    ok.append(("regression count",sum(1 for x in rows if x["delta"]<0)==r["hypotheses"]["H3_regressions_reported"]["detail"]["regressions"]))
    ok.append(("verdict",("TRANSFER_MATRIX_POSITIVE" if (statistics.mean(w)>0 and statistics.mean(c)>=0) else "TRANSFER_MATRIX_NOT_POSITIVE")==r["verdict"]))
    ok.append(("status",r["status"]=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"))
    ok.append(("model calls",r["design"]["model_calls"]==0))
    ok.append(("cells",len(rows)==54))
    bad=[n for n,g in ok if not g]
    for n,g in ok: print(("PASS " if g else "FAIL ")+n)
    print(f"{len(ok)-len(bad)}/{len(ok)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
