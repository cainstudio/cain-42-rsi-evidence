#!/usr/bin/env python3
"""E247 standalone verifier: recomputes arms, bootstrap, validity and verdict."""
import hashlib,json,random,sys
from pathlib import Path
STATUS="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"; ENGINE={"env.py","sandbox.py","policy.py","model.py","run.py","prereg.py"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b'')
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def boot(diffs,n=2000,seed=247):
    r=random.Random(seed); m=[]
    for _ in range(n): m.append(sum(diffs[r.randrange(len(diffs))] for _ in range(len(diffs)))/len(diffs))
    m.sort(); mean=sum(diffs)/len(diffs)
    return {"mean_diff":mean,"ci95":[m[int(0.025*n)],m[int(0.975*n)-1]],"p_one_sided":(sum(1 for x in m if x>=0)+1)/(n+1)}
def main():
    B=Path(sys.argv[1] if len(sys.argv)>1 else '.'); checks=[]
    def ck(n,ok,d=''): checks.append({'check':n,'ok':bool(ok),'detail':str(d)[:300]})
    man=json.loads((B/'E247_MANIFEST.json').read_text()); ck('status',man.get('status')==STATUS); ck('label',man.get('label') in ('CODE_RSI_SUPPORTED','NOT_SUPPORTED'))
    body={k:v for k,v in man.items() if k!='signature'}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(body)); ck('signature',True)
    except Exception as ex: ck('signature',False,ex)
    files=man.get('files',{}); ck('files',all((B/k).exists() for k in files)); ck('hashes',not [k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]); ck('merkle',merkle(sorted(B/k for k in files if (B/k).exists()))==man.get('merkle_root'))
    present={str(x.relative_to(B)) for x in B.rglob('*') if x.is_file() and '__pycache__' not in x.parts}
    extra={'E247_MANIFEST.json','E247_SIGNED_BODY.json','E247_VERIFICATION_RESULTS.json','MANIFEST.json','MERKLE_ROOT.txt','PUBLICATION.json','E247_OMEGA_SEAL.json','E247_TAMPER_RESULTS.json'}
    ck('no unlisted',not (present-set(files)-extra),sorted(present-set(files)-extra)[:5]); ck('code withheld',not any((B/n).exists() for n in ENGINE))
    pre=json.loads((B/'E247_PREREGISTRATION.json').read_text()); frz=json.loads((B/'E247_PREREGISTRATION_FREEZE.json').read_text()); rep=json.loads((B/'E247_RUN_REPORT.json').read_text()); salt=json.loads((B/'E247_SALT_REVEALED.json').read_text())['salt']
    ck('prereg hash',sha((B/'E247_PREREGISTRATION.json').read_bytes())==frz['preregistration_sha256']); ck('freeze before run',frz['frozen_at']<=rep['generated_at']); ck('salt',sha(bytes.fromhex(salt))==pre['salt_commitment_sha256'])
    ext=json.loads((B/'E247_EXTERNAL_REVIEW_STATUS.json').read_text()); ck('external review not faked',ext.get('status')=='NOT_OBTAINED')
    arms=rep['arms']; ck('arms',len(arms)>=6)
    for k,a in arms.items():
        pw=a['sealed_per_world']; ck(f'{k} count',len(pw)==24); ck(f'{k} mean',abs(sum(pw)/len(pw)-a['sealed_mean'])<1e-12)
    f=arms['final']['sealed_per_world']; H={}
    for name,ctrl in (('H1_gt_best_prior','G0'),('H2_gt_compute_matched','compute16'),('H3_gt_random','random')):
        b=boot([x-y for x,y in zip(f,arms[ctrl]['sealed_per_world'])]); exp='SUPPORTED' if (b['mean_diff']>0 and b['ci95'][0]>0) else 'NOT_SUPPORTED'; H[name]=exp
        ck(f'{name} verdict',rep['hypotheses'][name]['verdict']==exp and abs(rep['hypotheses'][name]['mean_diff']-b['mean_diff'])<1e-9,b)
    ck('H4',rep['hypotheses']['H4_code_validity']['verdict']==('SUPPORTED' if rep['hypotheses']['H4_code_validity']['valid']/max(1,rep['hypotheses']['H4_code_validity']['attempted'])>=0.9 else 'NOT_SUPPORTED'))
    verdict='CODE_RSI_SUPPORTED' if all(H[k]=='SUPPORTED' for k in H) and rep['hypotheses']['H4_code_validity']['verdict']=='SUPPORTED' else 'NOT_SUPPORTED'
    ck('verdict',verdict==rep['verdict']==man['label'],f'{verdict} vs {rep["verdict"]}')
    passed=sum(1 for c in checks if c['ok']); print(json.dumps({'schema':'cain42.e247.verify.v1','checks':len(checks),'passed':passed,'failed':[c for c in checks if not c['ok']],'verdict':verdict},ensure_ascii=False)); return 0 if passed==len(checks) else 1
if __name__=='__main__': sys.exit(main())
