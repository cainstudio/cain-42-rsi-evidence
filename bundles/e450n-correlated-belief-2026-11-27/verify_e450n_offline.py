#!/usr/bin/env python3
"""E450-N standalone verifier (record level; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"; OK=FAIL=0
def check(n,c,d=""):
    global OK,FAIL
    if c: OK+=1; print(f"PASS {n}"+(f" · {d}" if d else ""))
    else: FAIL+=1; print(f"FAIL {n}"+(f" · {d}" if d else ""))
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def merkle(hs):
    l=sorted(hs)
    if not l: return sha(b"")
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0]
def main(d):
    d=Path(d); man=json.loads((d/"E450N_MANIFEST.json").read_text()); rep=json.loads((d/"E450N_RUN_REPORT.json").read_text())
    pre=json.loads((d/"E450N_PREREGISTRATION.json").read_text()); salts=json.loads((d/"SALTS.json").read_text())
    check("schema",rep["schema"]=="cain42.e450n.run.v1")
    check("status line",rep["status"]==S and S in (d/"E450N_FINAL_REPORT.md").read_text())
    check("manifest",man["schema"]=="cain42.e450n.manifest.v1" and man["evolution"]=="E450-N")
    check("manifest label",man["label"]==rep["verdict"])
    check("salt commitment",sha(json.dumps(salts,sort_keys=True).encode())==pre["salt_commitment_sha256"])
    body={k:v for k,v in man.items() if k!="signature"}
    pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
    try: pub.verify(bytes.fromhex(man["signature"]),canon(body)); ok=True
    except InvalidSignature: ok=False
    check("manifest signature",ok)
    bad=[n for n,h in man["files"].items() if not (d/n).exists() or sha((d/n).read_bytes())!=h]
    check("file hashes",not bad,f"{len(man['files'])} files")
    check("merkle root",merkle(list(man["files"].values()))==man["merkle_root"])
    check("no model calls",rep["headline"]["model_calls"]==0)
    def v(s,a,k): return rep["measurements"][s][a][k]
    h1=v("primary","shared","accepted")<=0.10 and abs(v("primary","shared","agreement")-1.0)<=1e-9
    h2=v("primary","independent","accepted")>=v("primary","shared","accepted")+0.20
    h3=v("primary","independent","false_denials")<=0.30
    h4=v("primary","shared_audit","accepted")>=0.95
    h5=(v("replication","shared","accepted")<=0.10 and abs(v("replication","shared","agreement")-1.0)<=1e-9
        and v("replication","independent","accepted")>=v("replication","shared","accepted")+0.20
        and v("replication","independent","false_denials")<=0.30
        and v("replication","shared_audit","accepted")>=0.95)
    for name,val in (("H1",h1),("H2",h2),("H3",h3),("H4",h4),("H5",h5)):
        key=next(k for k in rep["hypotheses"] if k.startswith(name))
        check(f"{name} recompute",val==(rep["hypotheses"][key]["verdict"]=="SUPPORTED"))
    core=[h1,h2,h3,h4,h5]
    verdict=("CORRELATED_BELIEF_TRAP_SUPPORTED" if all(core) else ("PARTIAL" if sum(core)>=3 else "NOT_SUPPORTED"))
    check("verdict recompute",verdict==rep["verdict"],verdict)
    check("shared agreement is unanimous",abs(v("primary","shared","agreement")-1.0)<=1e-9)
    check("independence decorrelates",v("primary","independent","agreement")<0.75)
    check("re-verification recovers",v("primary","shared_audit","accepted")>=0.95)
    check("external review blocked",rep["hypotheses"]["H6_external_review"]["verdict"]=="BLOCKED")
    src=[p.name for p in d.rglob("*") if p.is_file() and p.suffix==".py" and "verify" not in p.name]
    check("engine source withheld",not src,str(src))
    print(f"\n{OK}/{OK+FAIL} checks passed"); print("Record-level verification: the simulation is not re-executed (source withheld)."); print(S)
    return 0 if FAIL==0 else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
