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
    d=Path(d); r=json.loads((d/"P7_RUN_REPORT.json").read_text()); m=json.loads((d/"MANIFEST.json").read_text())
    rows=r["rows"]
    def mm(a): return statistics.mean([x["delta"] for x in rows if x["arm"]==a])
    ok=[("manifest",all((d/k).exists() and sha((d/k).read_bytes())==v for k,v in m["files"].items())),
        ("merkle",merkle(list(m["files"].values()))==(d/"MERKLE_ROOT.txt").read_text().strip()),
        ("H1",(mm("PAIRED")>mm("UNPAIRED"))==r["hypotheses"]["H1_paired_beats_unpaired_integer"]["pass"]),
        ("H2",(max(x["selected"] for x in rows)>0)==r["hypotheses"]["H2_arm_leaves_floor"]["pass"]),
        ("H3",(mm("PAIRED")>0)==r["hypotheses"]["H3_paired_positive"]["pass"]),
        ("verdict",("SELECTION_TRANSFERS_TO_SECOND_SUBSTRATE" if (max(x["selected"] for x in rows)>0 and mm("PAIRED")>mm("UNPAIRED") and mm("PAIRED")>0) else ("SECOND_SUBSTRATE_STILL_FLOOR" if max(x["selected"] for x in rows)==0 else "SELECTION_DOES_NOT_TRANSFER"))==r["verdict"]),
        ("status",r["status"]=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"),
        ("model calls",r["design"]["model_calls"]==0)]
    bad=[n for n,g in ok if not g]
    for n,g in ok: print(("PASS " if g else "FAIL ")+n)
    print(f"{len(ok)-len(bad)}/{len(ok)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
