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
    man=json.loads((B/'E298_MANIFEST.json').read_text()); ck('status',man.get('status')==S); ck('label',man.get('label')=='CANONICAL_INDEX_V5')
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck('signature',True)
    except Exception as ex: ck('signature',False,ex)
    files=man.get('files',{}); ck('files',all((B/k).exists() for k in files)); ck('hashes',not [k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]); ck('merkle',merkle(sorted(B/k for k in files if (B/k).exists()))==man.get('merkle_root'))
    idx=json.loads((B/'E298_CANONICAL_EVIDENCE_INDEX.json').read_text()); T=idx['totals']; rows=idx['evolutions']
    ck('54 rows',len(rows)==54 and T['evolutions']==54); ck('54 seals',T['seals']==54 and T['allowed']==54)
    ck('E295 present',any(r['evolution']=='E295' for r in rows)); ck('E298 absent',not any(r['evolution']=='E298' for r in rows))
    ck('E296 present',any(r['evolution']=='E296' for r in rows)); ck('E297 present',any(r['evolution']=='E297' for r in rows))
    ck('totals recompute',sum(r['hypotheses_supported'] for r in rows)==T['supported_hypotheses'] and sum(r['hypotheses_total'] for r in rows)==T['hypotheses'])
    ck('0 reviewers',T['external_review_obtained']==0 and json.loads((B/'E298_REVIEWER_REGISTRY.json').read_text())['status']=='NOT_OBTAINED')
    ck('withdrawn recorded',idx['withdrawn'][0]['evolution']=='E295-CVS' and idx['withdrawn'][0]['replacement']=='E296')
    passed=sum(1 for x in c if x['ok'])
    print(json.dumps({'schema':'cain42.e298.verify.v1','checks':len(c),'passed':passed,'failed':[x for x in c if not x['ok']],'totals':T,'external_review':'NOT_OBTAINED'},ensure_ascii=False))
    return 0 if passed==len(c) else 1
if __name__=='__main__': sys.exit(main())
