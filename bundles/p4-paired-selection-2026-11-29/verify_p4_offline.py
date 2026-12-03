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
    d=Path(d); r=json.loads((d/"P4_RUN_REPORT.json").read_text()); m=json.loads((d/"MANIFEST.json").read_text())
    cells=r["cells"]; ok=[("manifest files",all((d/k).exists() and sha((d/k).read_bytes())==v for k,v in m["files"].items())),
                          ("merkle root",merkle(list(m["files"].values()))==(d/"MERKLE_ROOT.txt").read_text().strip())]
    def w(a): return [c["delta"] for c in cells if c["arm"]==a and c["source"]==c["target"]]
    def x(a): return [c["delta"] for c in cells if c["arm"]==a and c["source"]!=c["target"]]
    def reg(a): return sum(1 for c in cells if c["arm"]==a and c["delta"]<0)
    ok.append(("H1",(statistics.mean(w("PAIRED"))>statistics.mean(w("CURRENT")))==r["hypotheses"]["H1_paired_within_better"]["pass"]))
    ok.append(("H2",(reg("PAIRED")<reg("CURRENT"))==r["hypotheses"]["H2_paired_fewer_regressions"]["pass"]))
    ok.append(("H3",(statistics.mean(x("PAIRED"))>=statistics.mean(x("CURRENT")))==r["hypotheses"]["H3_paired_cross_non_inferior"]["pass"]))
    ok.append(("regression counts",(reg("PAIRED"),reg("CURRENT"))==(r["summary"]["regressions_paired"],r["summary"]["regressions_current"])))
    ok.append(("verdict",("PAIRED_SELECTION_SUPPORTED" if (statistics.mean(w("PAIRED"))>statistics.mean(w("CURRENT")) and reg("PAIRED")<reg("CURRENT")) else "PAIRED_SELECTION_NOT_SUPPORTED")==r["verdict"]))
    ok.append(("arms",sorted({c["arm"] for c in cells})==["CURRENT","PAIRED"]))
    ok.append(("status",r["status"]=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"))
    ok.append(("model calls",r["design"]["model_calls"]==0))
    bad=[n for n,g in ok if not g]
    for n,g in ok: print(("PASS " if g else "FAIL ")+n)
    print(f"{len(ok)-len(bad)}/{len(ok)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
