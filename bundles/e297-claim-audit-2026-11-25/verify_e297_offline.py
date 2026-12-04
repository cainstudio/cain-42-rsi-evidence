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
    man=json.loads((B/'E297_MANIFEST.json').read_text()); ck('status',man.get('status')==S); ck('label',man.get('label')=='CLAIM_AUDIT_DEFECTS')
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck('signature',True)
    except Exception as ex: ck('signature',False,ex)
    files=man.get('files',{}); ck('files',all((B/k).exists() for k in files)); ck('hashes',not [k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]); ck('merkle',merkle(sorted(B/k for k in files if (B/k).exists()))==man.get('merkle_root'))
    a=json.loads((B/'E297_AUDIT.json').read_text()); C=a['counts']
    ck('60 claims',C['claims_checked']==60); ck('16 status defects',C['status_defects']==16); ck('2 missing seals',C['missing_seals']==2); ck('0 missing pages',C['missing_evidence_pages']==0); ck('18 total',C['total_defects']==18)
    ck('no overstate',sum(1 for r in a['status_defects'] if r['defect']=='CLAIM_OVERSTATES')==0)
    ck('2 understate',sum(1 for r in a['status_defects'] if r['defect']=='CLAIM_UNDERSTATES')==2)
    ck('9 no verdict',sum(1 for r in a['status_defects'] if r['defect']=='NO_FORMAL_VERDICT')==9)
    ck('5 label mismatch',sum(1 for r in a['status_defects'] if r['defect']=='LABEL_MISMATCH')==5)
    ck('reviewer empty',json.loads((B/'E297_REVIEWER_REGISTRY.json').read_text())['status']=='NOT_OBTAINED')
    passed=sum(1 for x in c if x['ok'])
    print(json.dumps({'schema':'cain42.e297.verify.v1','checks':len(c),'passed':passed,'failed':[x for x in c if not x['ok']],'counts':C,'external_review':'NOT_OBTAINED'},ensure_ascii=False))
    return 0 if passed==len(c) else 1
if __name__=='__main__': sys.exit(main())
