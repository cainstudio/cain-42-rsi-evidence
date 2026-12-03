#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
S='AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL'
def canon(o): return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0] if leaves else sha(b'')
def main():
    B=Path(sys.argv[1] if len(sys.argv)>1 else '.'); c=[]
    def ck(n,ok,d=''): c.append({'check':n,'ok':bool(ok),'detail':str(d)[:250]})
    man=json.loads((B/'E294_MANIFEST.json').read_text()); ck('status',man.get('status')==S); ck('label',man.get('label')=='CORRELATION_RISK_PARTIAL')
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck('signature',True)
    except Exception as ex: ck('signature',False,ex)
    files=man.get('files',{}); ck('files',all((B/k).exists() for k in files)); ck('hashes',not [k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]); ck('merkle',merkle(sorted(B/k for k in files if (B/k).exists()))==man.get('merkle_root'))
    pre=json.loads((B/'E294_PREREGISTRATION.json').read_text()); frz=json.loads((B/'E294_PREREGISTRATION_FREEZE.json').read_text())
    ck('prereg frozen',sha((B/'E294_PREREGISTRATION.json').read_bytes())==frz['preregistration_sha256'])
    salt=json.loads((B/'E294_SALT_REVEALED.json').read_text())['salt']; ck('salt commitment',all(sha(bytes.fromhex(v))==pre['salt_commitment_sha256'][k] for k,v in salt.items()))
    rows=json.loads((B/'E294_ROWS.json').read_text()); ck('384 cells',len(rows)==384)
    ck('0 false cross10',sum(r['cross10']['false'] for r in rows)==0); ck('0 false audit',sum(r['cross10_audit40']['false'] for r in rows)==0)
    res=json.loads((B/'E294_RESULTS.json').read_text()); H=res['hypotheses']
    ck('verdict PARTIAL',res['verdict']=='PARTIAL')
    ck('H1 failed',H['H1_corr100_false']['verdict']=='NOT_SUPPORTED')
    ck('H2 supported',H['H2_audit_restores']['verdict']=='SUPPORTED')
    ck('H3 23',H['H3_honest']['correct']==23)
    ck('H5 1.062',abs(H['H5_cost']['ratio']-1.062)<1e-3)
    ck('H6 failed',H['H6_replication']['verdict']=='NOT_SUPPORTED')
    ck('H7 blocked',H['H7_external_review']['verdict']=='BLOCKED')
    ck('reviewer empty',json.loads((B/'E294_REVIEWER_REGISTRY.json').read_text())['status']=='NOT_OBTAINED')
    passed=sum(1 for x in c if x['ok'])
    print(json.dumps({'schema':'cain42.e294.verify.v1','checks':len(c),'passed':passed,'failed':[x for x in c if not x['ok']],'verdict':res['verdict'],'external_review':'NOT_OBTAINED'},ensure_ascii=False))
    return 0 if passed==len(c) else 1
if __name__=='__main__': sys.exit(main())
