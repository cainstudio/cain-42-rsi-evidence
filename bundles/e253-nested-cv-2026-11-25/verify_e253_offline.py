#!/usr/bin/env python3
import hashlib,json,random,sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"; ENG={"env.py","policies.py","trace.py","run.py","prereg.py"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b'')
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def boot(diffs,n=2000,seed=253):
    r=random.Random(seed); m=[]
    for _ in range(n): m.append(sum(diffs[r.randrange(len(diffs))] for _ in range(len(diffs)))/len(diffs))
    m.sort(); mean=sum(diffs)/len(diffs)
    return {"mean_diff":mean,"ci95":[m[int(0.025*n)],m[int(0.975*n)-1]],"p_one_sided":(sum(1 for x in m if x>=0)+1)/(n+1)}
def main():
    B=Path(sys.argv[1] if len(sys.argv)>1 else '.'); c=[]
    def ck(n,ok,d=''): c.append({'check':n,'ok':bool(ok),'detail':str(d)[:300]})
    man=json.loads((B/'E253_MANIFEST.json').read_text()); ck('status',man.get('status')==S); ck('label',man.get('label') in ('CV_SELECTION_SUPPORTED','NOT_SUPPORTED'))
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck('signature',True)
    except Exception as ex: ck('signature',False,ex)
    files=man.get('files',{}); ck('files',all((B/k).exists() for k in files)); ck('hashes',not [k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]); ck('merkle',merkle(sorted(B/k for k in files if (B/k).exists()))==man.get('merkle_root'))
    present={str(x.relative_to(B)) for x in B.rglob('*') if x.is_file() and '__pycache__' not in x.parts}; extra={'E253_MANIFEST.json','E253_SIGNED_BODY.json','E253_VERIFICATION_RESULTS.json','MANIFEST.json','MERKLE_ROOT.txt','PUBLICATION.json','E253_OMEGA_SEAL.json','E253_TAMPER_RESULTS.json'}
    ck('no unlisted',not (present-set(files)-extra),sorted(present-set(files)-extra)[:5]); ck('code withheld',not any((B/n).exists() for n in ENG))
    pre=json.loads((B/'E253_PREREGISTRATION.json').read_text()); frz=json.loads((B/'E253_PREREGISTRATION_FREEZE.json').read_text()); rep=json.loads((B/'E253_RUN_REPORT.json').read_text()); salt=json.loads((B/'E253_SALT_REVEALED.json').read_text())['salt']
    ck('prereg hash',sha((B/'E253_PREREGISTRATION.json').read_bytes())==frz['preregistration_sha256']); ck('freeze before run',frz['frozen_at']<=rep['generated_at']); ck('salt',sha(bytes.fromhex(salt))==pre['salt_commitment_sha256'])
    ext=json.loads((B/'E253_EXTERNAL_REVIEW_STATUS.json').read_text()); ck('external not faked',ext.get('status')=='NOT_OBTAINED'); ck('deviations',(B/'E253_DEVIATIONS.json').exists())
    prev='0'*64
    for rec in rep['checkpoints']:
        d=B/'checkpoints'/f"gen{rec['gen']}"
        ok=d.exists() and sha((d/'candidates.json').read_bytes())==rec['candidates_sha256'] and sha((d/'scores.json').read_bytes())==rec['scores_sha256'] and rec['prev']==prev
        ck(f"checkpoint gen{rec['gen']}",ok); prev=rec['hash']
    ck('resume',rep['hypotheses']['H4_hardening'].get('resume') is True)
    arms=rep['arms']
    for k,a in arms.items(): ck(f'{k} n',len(a['sealed_per_world'])==24); ck(f'{k} mean',abs(sum(a['sealed_per_world'])/24-a['sealed_mean'])<1e-12)
    H={}
    for name,ctrl in (('H1_cv_gt_G0','G0'),('H2_gt_compute','compute48'),('H3_gt_random','random'),('H5_val_gt_train','train_selected')):
        b=boot([a-c2 for a,c2 in zip(arms['final']['sealed_per_world'],arms[ctrl]['sealed_per_world'])]); exp='SUPPORTED' if (b['mean_diff']>0 and b['ci95'][0]>0) else 'NOT_SUPPORTED'; H[name]=exp
        ck(f'{name} verdict',rep['hypotheses'][name]['verdict']==exp and abs(rep['hypotheses'][name]['mean_diff']-b['mean_diff'])<1e-9,b)
    verdict='CV_SELECTION_SUPPORTED' if all(H[k]=='SUPPORTED' for k in H) and rep['hypotheses']['H4_hardening']['verdict']=='SUPPORTED' else 'NOT_SUPPORTED'
    ck('verdict',verdict==rep['verdict']==man['label'],f'{verdict} vs {rep["verdict"]}')
    passed=sum(1 for x in c if x['ok']); print(json.dumps({'schema':'cain42.e253.verify.v1','checks':len(c),'passed':passed,'failed':[x for x in c if not x['ok']],'verdict':verdict},ensure_ascii=False)); return 0 if passed==len(c) else 1
if __name__=='__main__': sys.exit(main())
