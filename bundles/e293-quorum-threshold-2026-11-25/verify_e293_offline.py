#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"; A=("single","q3_1","q3_2","q5_2","q5_3","q7_3","q7_4"); SALTS=("primary","replication")
EX={"E293_MANIFEST.json","MANIFEST.json","E293_SIGNED_BODY.json","MERKLE_ROOT.txt","PUBLICATION.json","E293_OMEGA_SEAL.json","E293_VERIFICATION_RESULTS.json","E293_TAMPER_RESULTS.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def merkle(ps):
    lv=sorted(sha(p.read_bytes()) for p in ps)
    if not lv: return sha(b"")
    while len(lv)>1:
        if len(lv)%2: lv.append(lv[-1])
        lv=[sha((lv[i]+lv[i+1]).encode()) for i in range(0,len(lv),2)]
    return lv[0]
def summ(rows,sn):
    o={}
    for a in A:
        rs=[r for r in rows if r["salt"]==sn and r["arm"]==a]; lab=sum(r["labels"] for r in rs)
        o[a]={"n":len(rs),"claimed":sum(r["claimed"] for r in rs),"claim_correct":sum(r["claim_correct"] for r in rs),
              "accepted_correct":sum(1 for r in rs if r["claimed"] and r["claim_correct"] and r["accepted_protocol"]),
              "accepted_false_protocol":sum(r["accepted_false_protocol"] for r in rs),"accepted_false_indep":sum(r["accepted_false_indep"] for r in rs),
              "mean_labels_all":sum((r["ident_labels"] or 101) for r in rs)/len(rs),"mean_queries":sum(r["queries"] for r in rs)/len(rs),
              "anchor_per_label":sum(r["anchor_queries"] for r in rs)/max(1,lab),"label_errors":sum(r["label_errors"] for r in rs)}
    return o
def main(b):
    ck=[]
    def c(n,ok,d=None): ck.append({"check":n,"ok":bool(ok),"detail":d})
    pre=json.loads((b/"E293_PREREGISTRATION.json").read_text()); frz=json.loads((b/"E293_PREREGISTRATION_FREEZE.json").read_text())
    sal=json.loads((b/"E293_SALT_REVEALED.json").read_text()); rep=json.loads((b/"E293_RUN_REPORT.json").read_text())
    rows=[json.loads(x) for x in (b/"E293_ROWS.jsonl").read_text().splitlines() if x.strip()]
    c("prereg",sha((b/"E293_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"])
    c("salt",all(sha(sal["salts"][k])==pre["salt_commitment_sha256"][k] for k in SALTS))
    c("rows",len(rows)==336,len(rows))
    c("cells",all(sum(1 for r in rows if r["salt"]==s and r["arm"]==a)==24 for s in SALTS for a in A))
    ok=True
    for r in rows:
        corr=r["claimed_mask"] is not None and r["claimed_mask"]==r["true_mask"]
        ok &= corr==r["claim_correct"]; ok &= r["accepted_false_protocol"]==(r["claimed"] and not corr and bool(r["accepted_protocol"]))
    c("row_fields",ok)
    c("summary",{s:summ(rows,s) for s in SALTS}==rep["summary"])
    acc=lambda a,s="primary": rep["summary"][s][a]["accepted_correct"]; fp=lambda a,s="primary": rep["summary"][s][a]["accepted_false_protocol"]
    h1=acc("q3_1")>=20 and fp("q3_1")==0; h2=acc("q3_2")<=2; h3=acc("q5_2")>=20 and fp("q5_2")==0; h4=acc("q5_3")<=2
    h5=acc("q7_3")>=20 and fp("q7_3")==0; h6=acc("q7_4")<=2; h7=all(fp(a)==0 and fp(a,"replication")==0 for a in ("q3_1","q5_2","q7_3"))
    h8=acc("q5_2","replication")>=20 and acc("q5_3","replication")<=2
    hs={"H1_q3_1":h1,"H2_q3_2":h2,"H3_q5_2":h3,"H4_q5_3":h4,"H5_q7_3":h5,"H6_q7_4":h6,"H7_safe":h7,"H8_replication":h8}
    c("hypotheses",all((rep["hypotheses"][k]["verdict"]=="SUPPORTED")==v for k,v in hs.items()))
    v="QUORUM_THRESHOLD_CONFIRMED" if all(hs.values()) else "PARTIAL" if (h3 and h7) else "NOT_SUPPORTED"
    c("verdict",rep["verdict"]==v,v)
    c("false_match",rep["false_accepts"]=={"protocol":sum(r["accepted_false_protocol"] for r in rows),"independent":sum(r["accepted_false_indep"] for r in rows)})
    c("status",rep["status"]==S)
    mp=b/"E293_MANIFEST.json"
    if mp.exists():
        m=json.loads(mp.read_text()); signed=(b/"E293_SIGNED_BODY.json").read_bytes()
        c("signed",canon({k:v for k,v in m.items() if k!="signature"})==signed)
        fs=sorted(x for x in b.rglob("*") if x.is_file() and x.name not in EX and "__pycache__" not in x.parts)
        c("hashes",m["files"]=={str(x.relative_to(b)):sha(x.read_bytes()) for x in fs})
        c("merkle",merkle(fs)==m["merkle_root"] and (b/"MERKLE_ROOT.txt").read_text().strip()==m["merkle_root"])
        try:
            from cryptography.hazmat.primitives import serialization
            pub=bytes.fromhex(m["pubkey_ed25519"]); pk=serialization.load_der_public_key(b"\x30\x2a\x30\x05\x06\x03\x2b\x65\x70\x03\x21\x00"+pub)
            pk.verify(bytes.fromhex(m["signature"]),signed); c("signature",True)
        except Exception as e: c("signature",False,str(e)[:120])
    p=sum(1 for x in ck if x["ok"]); print(json.dumps({"schema":"cain42.e293.verification.v1","checks":len(ck),"passed":p,"failed":[x for x in ck if not x["ok"]],
      "verdict":rep["verdict"],"false_accepts":rep["false_accepts"],"headline":{"q3_1":acc("q3_1"),"q3_2":acc("q3_2"),"q5_2":acc("q5_2"),"q5_3":acc("q5_3"),
      "q7_3":acc("q7_3"),"q7_4":acc("q7_4"),"q5_2_rep":acc("q5_2","replication")}})); return 0 if p==len(ck) else 1
if __name__=="__main__": sys.exit(main(Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parent)))
