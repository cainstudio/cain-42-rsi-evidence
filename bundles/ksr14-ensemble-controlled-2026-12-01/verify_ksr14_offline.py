#!/usr/bin/env python3
import hashlib,json,math,statistics,sys
from pathlib import Path
REQ=["KSR14_REPORT.json","KSR14_ROWS.json","KSR14_PREREGISTRATION.json","KSR14_FREEZE.json","verify_ksr14_offline.py"]
DEV={"PAR4","XORAND","XORMAJ","DNF2"}
def sha(b): return hashlib.sha256(b).hexdigest()
def merk(hs):
    L=sorted(hs)
    while len(L)>1:
        if len(L)%2: L.append(L[-1])
        L=[sha((L[i]+L[i+1]).encode()) for i in range(0,len(L),2)]
    return L[0] if L else sha(b"")
def pair(a,b):
    d=[x-y for x,y in zip(a,b)];n=len(d);m=statistics.fmean(d);s=statistics.stdev(d);se=s/math.sqrt(n)
    from statistics import NormalDist
    p=2*(1-NormalDist().cdf(abs(m/se))) if se else 1.0
    return m,[m-1.96*se,m+1.96*se],p
def main():
    d=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
    e=[f for f in REQ if not (d/f).exists()]
    if e: print(json.dumps({"ok":False,"errors":e})); return 1
    r=json.loads((d/"KSR14_REPORT.json").read_text()); rows=json.loads((d/"KSR14_ROWS.json").read_text())
    man=json.loads((d/"MANIFEST.json").read_text()); root=(d/"MERKLE_ROOT.txt").read_text().strip()
    if merk(list(man["files"].values()))!=root or man.get("merkle_root")!=root: e.append("merkle")
    for n,h in man["files"].items():
        p=d/n
        if not p.exists() or sha(p.read_bytes())!=h: e.append("hash "+n)
    try:
        import base64
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(base64.b64decode(man["public_key_b64"])).verify(
            base64.b64decode(man["signature_b64"]),
            json.dumps(man["signed"],sort_keys=True,separators=(",",":")).encode())
    except Exception as ex: e.append("sig "+type(ex).__name__)
    pre=json.loads((d/"KSR14_PREREGISTRATION.json").read_text())
    frz=json.loads((d/"KSR14_FREEZE.json").read_text())
    if [sha(s.encode()) for s in pre["salts"]]!=frz["salt_commitments"]: e.append("salts")
    R=rows["rows"]
    def V(arm,src=None):
        src=src or R; return {k:v["acc"] for k,v in {}.items()} if False else {(x["salt"],x["family"],x["world"]):x["acc"] for x in src if x["arm"]==arm and x["family"] in DEV}
    dg,hu,rs,db=V("diag"),V("human"),V("restart"),V("double"); ks=sorted(dg)
    ens={k:max(hu[k],rs[k],db[k]) for k in ks}
    m2,c2,p2=pair([dg[k] for k in ks],[ens[k] for k in ks])
    m3,c3,_=pair([dg[k] for k in ks],[db[k] for k in ks])
    m4,c4,_=pair([dg[k] for k in ks],[hu[k] for k in ks])
    if abs(r["tests"]["H2_VS_ENSEMBLE"]["mean_diff"]-m2)>1e-5 or abs(r["tests"]["H3_VS_DOUBLE"]["mean_diff"]-m3)>1e-5: e.append("recompute")
    if (c2[0]>=0.10)!=bool(r["confirmed"]["H2_VS_ENSEMBLE"]): e.append("H2 decision")
    if (c3[0]>=0.10)!=bool(r["confirmed"]["H3_VS_DOUBLE"]): e.append("H3 decision")
    if (c4[0]>=0.10)!=bool(r["confirmed"]["H4_VS_HUMAN"]): e.append("H4 decision")
    if r["confirmed"].get("H8_EXTERNAL_REPRODUCTION") is not False: e.append("external")
    if "AGI: NOT ESTABLISHED" not in r["status_line"] or "RSI: EXPERIMENTAL" not in r["status_line"]: e.append("status")
    n_ok=sum(1 for k,v in r["confirmed"].items() if v and k!="H8_EXTERNAL_REPRODUCTION")
    exp="SUPPORTED" if all(r["confirmed"].get(k) for k in ("H1_NO_REGRESSION","H2_VS_ENSEMBLE","H3_VS_DOUBLE","H4_VS_HUMAN","H5_TRANSFER")) else ("PARTIAL" if sum(r["confirmed"].values())>=4 else "NOT_SUPPORTED")
    if r["verdict"]!=exp: e.append(f"verdict {r['verdict']} != {exp}")
    print(json.dumps({"ok":not e,"errors":e,"H2":round(m2,6),"H2_ci":c2,"H3":round(m3,6),"H4":round(m4,6)})); return 0 if not e else 1
raise SystemExit(main())
