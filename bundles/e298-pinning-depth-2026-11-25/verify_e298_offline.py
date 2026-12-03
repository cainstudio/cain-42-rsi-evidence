#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
S='AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL'; ENG={'world.py','covers.py','oracles.py','learner.py','pin.py','audit.py','run.py','prereg.py'}
GR=('A','B','C'); ARMS=('PIN','FULL','B80','R20')
def canon(o): return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b'')
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def summ(rows):
    n=len(rows); return {'n':n,'accepted':sum(1 for r in rows if r['accepted']),'accepted_correct':sum(1 for r in rows if r['accepted_correct']),
        'false_accept':sum(1 for r in rows if r['false_accept']),'correct':sum(1 for r in rows if r['correct']),'claim_correct':sum(1 for r in rows if r['claim_correct']),
        'failed':sum(1 for r in rows if r.get('failed')),'mean_total_labels':sum(r['total_labels'] for r in rows)/n,'mean_audit_labels':sum(r['audit_labels'] for r in rows)/n,
        'mean_learning_labels':sum(r['learning_labels'] for r in rows)/n,'truth_in':sum(1 for r in rows if r['truth_in'])}
def main():
    B=Path(sys.argv[1] if len(sys.argv)>1 else '.'); c=[]
    def ck(n,ok,d=''): c.append({'check':n,'ok':bool(ok),'detail':str(d)[:300]})
    man=json.loads((B/'E298_MANIFEST.json').read_text()); ck('status',man.get('status')==S); ck('label',man.get('label') in ('HYPOTHESIS_SPACE_PINNING_SUPPORTED','NOT_SUPPORTED'))
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck('signature',True)
    except Exception as ex: ck('signature',False,ex)
    files=man.get('files',{}); ck('files',all((B/k).exists() for k in files)); ck('hashes',not [k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]); ck('merkle',merkle(sorted(B/k for k in files if (B/k).exists()))==man.get('merkle_root'))
    present={str(x.relative_to(B)) for x in B.rglob('*') if x.is_file() and '__pycache__' not in x.parts}; extra={'E298_MANIFEST.json','E298_SIGNED_BODY.json','E298_VERIFICATION_RESULTS.json','MANIFEST.json','MERKLE_ROOT.txt','PUBLICATION.json','E298_OMEGA_SEAL.json','E298_TAMPER_RESULTS.json'}
    ck('no unlisted',not (present-set(files)-extra),sorted(present-set(files)-extra)[:5]); ck('code withheld',not any((B/n).exists() for n in ENG))
    pre=json.loads((B/'E298_PREREGISTRATION.json').read_text()); frz=json.loads((B/'E298_PREREGISTRATION_FREEZE.json').read_text()); rep=json.loads((B/'E298_RUN_REPORT.json').read_text()); rev=json.loads((B/'E298_SALT_REVEALED.json').read_text())
    ck('prereg hash',sha((B/'E298_PREREGISTRATION.json').read_bytes())==frz['preregistration_sha256']); ck('freeze before run',frz['frozen_at']<=rep['generated_at']); ck('salt commitments',all(sha(bytes.fromhex(rev['salts'][k]))==pre['salt_commitment_sha256'][k] for k in rev['salts']))
    ck('external not faked',json.loads((B/'E298_EXTERNAL_REVIEW_STATUS.json').read_text()).get('status')=='NOT_OBTAINED')
    rec=rep['checkpoint']; d=B/'checkpoints'/'gen0'
    ck('checkpoint chain',d.exists() and sha((d/'candidates.json').read_bytes())==rec['candidates_sha256'] and sha((d/'scores.json').read_bytes())==rec['scores_sha256'])
    ch=json.loads((d/'chain.json').read_text()); ck('checkpoint hash',sha(json.dumps({k:v for k,v in ch.items() if k!='hash'},sort_keys=True).encode())==ch['hash']); ck('resume',rep['hypotheses']['H5_checkpoint_resume'].get('resume') is True)
    for salt,st in rep['sets'].items():
        rows=st['rows']; ck(f'{salt} n',len(rows)==864,len(rows))
        for g in GR:
            for arm in ARMS:
                k=f'{g}|{arm}'; exp=summ([r for r in rows if r['grammar']==g and r['arm']==arm]); ck(f'{salt} {k}',exp==st['summary'][k],f'{exp} vs {st["summary"][k]}')
    def mt(salt,arm):
        rs=[r for r in rep['sets'][salt]['rows'] if r['arm']==arm]; return sum(r['total_labels'] for r in rs)/len(rs)
    H=rep['hypotheses']; pin_false=sum(1 for r in rep['sets']['primary']['rows']+rep['sets']['replication']['rows'] if r['arm']=='PIN' and r['false_accept'])
    h2=all(rep['sets'][s]['summary'][f'{g}|PIN']['accepted_correct']>=rep['sets'][s]['summary'][f'{g}|FULL']['accepted_correct'] for s in ('primary','replication') for g in GR)
    h3=mt('primary','PIN')<=0.5*mt('primary','FULL'); h4=pin_false==0 and h2 and mt('replication','PIN')<=0.5*mt('replication','FULL')
    exp={'H1_pin_no_false':pin_false==0,'H2_pin_ge_full':h2,'H3_pin_cheaper':h3,'H4_replication':h4,'H5_checkpoint_resume':H['H5_checkpoint_resume'].get('resume') is True}
    for k,ok in exp.items():
        want='SUPPORTED' if ok else 'NOT_SUPPORTED'; ck(f'{k} verdict',H[k]['verdict']==want,f'{H[k]["verdict"]} vs {want}')
    verdict='HYPOTHESIS_SPACE_PINNING_SUPPORTED' if all(exp.values()) else 'NOT_SUPPORTED'; ck('verdict',verdict==rep['verdict']==man['label'],f'{verdict} vs {rep["verdict"]}')
    ck('decisions',len(rep['sets']['primary']['rows'])+len(rep['sets']['replication']['rows'])==1728)
    passed=sum(1 for x in c if x['ok']); print(json.dumps({'schema':'cain42.e298.verify.v1','checks':len(c),'passed':passed,'failed':[x for x in c if not x['ok']],'verdict':verdict},ensure_ascii=False)); return 0 if passed==len(c) else 1
if __name__=='__main__': sys.exit(main())
