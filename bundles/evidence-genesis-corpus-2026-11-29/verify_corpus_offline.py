#!/usr/bin/env python3
"""Recompute the corpus counts from the raw rows and check the manifest. Stdlib only."""
import hashlib, json, sys
from collections import Counter
from pathlib import Path
ok=0; fail=[]
def check(c,l):
    global ok
    if c: ok+=1
    else: fail.append(l)
root=Path(sys.argv[1] if len(sys.argv)>1 else ".")
s=json.loads((root/"CORPUS_SUMMARY.json").read_text())
st=json.loads((root/"CAIN42_INTELLIGENCE_STATE.json").read_text())
c=Counter(r.get("class") for r in st["rows"])
check(sum(c.values())==s["counts"]["total"], "total")
for k,v in c.items():
    check(s["counts"]["by_class"].get(k)==v, f"class {k}")
check(s["counts"]["unsealed"]==len(st.get("unsealed",[])), "unsealed")
man=json.loads((root/"MANIFEST.json").read_text())
for n,h in man["files"].items():
    p=root/n
    check(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==h, f"hash {n}")
check(s["status_line"]=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL", "status")
print(f"corpus verifier: {ok} passed, {len(fail)} failed")
for f in fail: print("  FAIL:",f)
sys.exit(0 if not fail else 1)
