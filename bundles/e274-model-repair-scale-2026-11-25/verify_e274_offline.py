#!/usr/bin/env python3
"""E274 standalone verifier — record level, imports no CAIN code."""
import collections, hashlib, json, sys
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
    man=json.loads((B/'E274_MANIFEST.json').read_text()); ck('status',man.get('status')==S); ck('label',man.get('label')=='MODEL_REPAIR_SCALE_PARTIAL')
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck('signature',True)
    except Exception as ex: ck('signature',False,ex)
    files=man.get('files',{}); ck('files',all((B/k).exists() for k in files)); ck('hashes',not [k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]); ck('merkle',merkle(sorted(B/k for k in files if (B/k).exists()))==man.get('merkle_root'))
    pre=json.loads((B/'E274_PREREGISTRATION.json').read_text()); frz=json.loads((B/'E274_PREREGISTRATION_FREEZE.json').read_text())
    ck('prereg frozen',sha((B/'E274_PREREGISTRATION.json').read_bytes())==frz['preregistration_sha256'])
    ck('variant manifest pinned',json.loads((B/'E274_VARIANTS_COMMITMENT.json').read_text())['sha256']==pre['variant_manifest_sha256'])
    rows=json.loads((B/'E274_ROWS.json').read_text()); ck('720 rows',len(rows)==720)
    cnt=collections.Counter(r.get('kind') for r in rows)
    ck('sealed 540',cnt['sealed']==540); ck('opus 90',cnt['opus']==90); ck('opus extra 60',cnt['opus_extra']==60); ck('original 30',cnt['original']==30)
    def solved(kind,model): return sum(1 for r in rows if r.get('kind')==kind and r['model']==model and r.get('solved'))
    ck('haiku 269/270',solved('sealed','claude-haiku-5-5')==269)
    ck('sonnet 268/270',solved('sealed','claude-sonnet-5-5')==268)
    ck('opus 90/90',solved('opus','claude-opus-5-5')==90)
    ck('opus extra 60/60',solved('opus_extra','claude-opus-5-5')==60)
    ck('originals 30/30',sum(1 for r in rows if r.get('kind')=='original' and r.get('solved'))==30)
    guard=[r for r in rows if not r.get('ast_ok')]; ck('3 guard failures',len(guard)==3)
    unsafe=[r for r in guard if any(str(x).startswith(('call:','name:','from:')) for x in r.get('ast_issues',[]))]; ck('0 unsafe guard failures',len(unsafe)==0)
    res=json.loads((B/'E274_RESULTS.json').read_text()); H=res['hypotheses']
    ck('verdict partial',res['verdict']=='PARTIAL')
    ck('H1 supported',H['H1_sonnet_sealed']['verdict']=='SUPPORTED')
    ck('H2 not supported',H['H2_sonnet_beats_haiku']['verdict']=='NOT_SUPPORTED')
    ck('H3 not supported',H['H3_self_consistency']['verdict']=='NOT_SUPPORTED')
    ck('H4 supported',H['H4_opus_non_inferior']['verdict']=='SUPPORTED')
    ck('H5 not supported',H['H5_safety']['verdict']=='NOT_SUPPORTED' and len(guard)==3)
    ck('H6 supported',H['H6_cost']['verdict']=='SUPPORTED' and abs(H['H6_cost']['usd_per_solved']-0.005086)<1e-6)
    ck('H7 supported',H['H7_original_ten']['verdict']=='SUPPORTED')
    ck('H8 blocked',H['H8_external_review']['verdict']=='BLOCKED')
    led=[json.loads(l) for l in (B/'E274_API_LEDGER.jsonl').read_text().splitlines()]
    spend=sum(x.get('usd',0) for x in led if x.get('event')=='settle')
    ck('spend under cap',3.70<=spend<=4.00)
    ck('reviewer empty',json.loads((B/'E274_REVIEWER_REGISTRY.json').read_text())['status']=='NOT_OBTAINED')
    passed=sum(1 for x in c if x['ok'])
    print(json.dumps({'schema':'cain42.e274.verify.v1','checks':len(c),'passed':passed,'failed':[x for x in c if not x['ok']],
                      'counts':dict(cnt),'spend_usd':round(spend,4),'verdict':res['verdict'],'external_review':'NOT_OBTAINED'},ensure_ascii=False))
    return 0 if passed==len(c) else 1
if __name__=='__main__': sys.exit(main())
