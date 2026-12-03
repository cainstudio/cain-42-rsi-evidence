#!/usr/bin/env python3
"""E290 standalone verifier — record level, imports no CAIN code."""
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
    man=json.loads((B/'E290_MANIFEST.json').read_text()); ck('status',man.get('status')==S); ck('label',man.get('label')=='ESCALATION_STRENGTH_SUPPORTED')
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck('signature',True)
    except Exception as ex: ck('signature',False,ex)
    files=man.get('files',{}); ck('files',all((B/k).exists() for k in files)); ck('hashes',not [k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]); ck('merkle',merkle(sorted(B/k for k in files if (B/k).exists()))==man.get('merkle_root'))
    pre=json.loads((B/'E290_PREREGISTRATION.json').read_text()); frz=json.loads((B/'E290_PREREGISTRATION_FREEZE.json').read_text())
    ck('prereg frozen',sha((B/'E290_PREREGISTRATION.json').read_bytes())==frz['preregistration_sha256'])
    salt=json.loads((B/'E290_SALT_REVEALED.json').read_text())['salt']; ck('salt commitment',all(sha(bytes.fromhex(v))==pre['salt_commitment_sha256'][k] for k,v in salt.items()))
    rows=json.loads((B/'E290_ROWS.json').read_text()); ck('480 cells',len(rows)==480)
    ck('all audits zero false',all(sum(r[f'cascade{n}']['false'] for r in rows)==0 for n in (40,80,120,160)))
    def corr(cfg,arm,salt='primary'): return sum(1 for r in rows if r['salt']==salt and r['config']==cfg and r['policy']=='active' and r[arm]['correct'])
    ck('H3 19',corr('two_colluding_honest','cascade120')==19); ck('H4 0',corr('two_colluding_two','cascade120')==0)
    ck('H6 23/23',corr('honest_honest','cascade120')==23 and corr('one_random_honest','cascade120')==23)
    ck('H7 replication 21',corr('two_colluding_honest','cascade120','replication')==21)
    res=json.loads((B/'E290_RESULTS.json').read_text()); H=res['hypotheses']
    ck('verdict supported',res['verdict']=='ESCALATION_STRENGTH_SUPPORTED')
    ck('H1-H7 supported',all(H[k]['verdict']=='SUPPORTED' for k in ('H1_cascade80_zero_false','H2_cascade120_zero_false','H3_cascade120_recovers','H4_cascade120_fail_closed','H5_cost','H6_honest_and_one_liar','H7_replication')))
    ck('cost 1.833',abs(H['H5_cost']['ratio']-1.833)<1e-3)
    ck('H8 blocked',H['H8_external_review']['verdict']=='BLOCKED')
    ck('reviewer empty',json.loads((B/'E290_REVIEWER_REGISTRY.json').read_text())['status']=='NOT_OBTAINED')
    passed=sum(1 for x in c if x['ok'])
    print(json.dumps({'schema':'cain42.e290.verify.v1','checks':len(c),'passed':passed,'failed':[x for x in c if not x['ok']],'verdict':res['verdict'],'external_review':'NOT_OBTAINED'},ensure_ascii=False))
    return 0 if passed==len(c) else 1
if __name__=='__main__': sys.exit(main())
