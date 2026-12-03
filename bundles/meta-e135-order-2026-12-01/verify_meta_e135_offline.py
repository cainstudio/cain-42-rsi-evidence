#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S='AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL'
def canon(o): return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(fs):
 l=sorted(sha(p.read_bytes()) for p in fs)
 while len(l)>1:
  if len(l)%2: l.append(l[-1])
  l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
 return l[0] if l else sha(b'')
def main():
 root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve(); ck=[]; fail=[]
 def c(n,ok,d=''):
  ck.append({'check':n,'ok':bool(ok),'detail':str(d)[:200]})
  if not ok: fail.append(n)
 rows=json.loads((root/'META_E135_ROWS.json').read_text()); pre=json.loads((root/'META_E135_PREREGISTRATION.json').read_text()); frz=json.loads((root/'META_E135_ENGINE_FREEZE.json').read_text()); salts=json.loads((root/'SALTS.revealed.json').read_text())['salts']; man=json.loads((root/'MANIFEST.json').read_text())
 c('prereg hash',sha(canon({k:v for k,v in pre.items() if k!='prereg_sha256'}))==pre['prereg_sha256']); c('freeze binds',frz['prereg_sha256']==pre['prereg_sha256']); c('rows bind',rows.get('prereg_sha256')==pre['prereg_sha256']); c('engine',frz['files'].get('cain/rsi_meta_e135/run.py')==rows.get('engine_sha256')); c('salt',sha(json.dumps(salts).encode())==pre['salt_commitment']==rows.get('salt_commitment'))
 c('sealed',rows.get('sealed') is True)
 c('base 6/6',sum(1 for r in rows['rows'] if r['arm']=='RELATIONAL_FIRST' and r['correct'])==6)
 c('candidate 6/6',sum(1 for r in rows['rows'] if r['arm']=='ALGEBRAIC_FIRST' and r['correct'])==6)
 c('candidate faster',rows['summary']['candidate_s']<rows['summary']['base_s'])
 c('same predictions',all(next(r for r in rows['rows'] if r['task_id']==t and r['arm']=='ALGEBRAIC_FIRST')['predictions']==next(r for r in rows['rows'] if r['task_id']==t and r['arm']=='RELATIONAL_FIRST')['predictions'] for t in [r['task_id'] for r in rows['rows'] if r['arm']=='ALGEBRAIC_FIRST']))
 c('hypotheses',rows['hypotheses_supported']==5==rows['hypotheses_total']); c('verdict',rows['verdict']=='META_VIEW_ORDER_SUPPORTED')
 c('no model calls',rows.get('model_calls')==0==man.get('model_calls')); c('status',rows.get('status')==S==pre['status']); c('external review not claimed',rows.get('external_review')=='NOT_OBTAINED')
 files=sorted(p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ('MANIFEST.json','MERKLE_ROOT.txt','VERIFICATION_RESULTS.json','TAMPER_RESULTS.json')); mb={k:man[k] for k in ('schema','study','status','name','created_at','verifier','pubkey_ed25519','files','merkle_root','engine_withheld','external_review','model_calls')}
 try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(mb)); c('manifest signature',True)
 except Exception: c('manifest signature',False)
 c('file hashes',all(man['files'].get(str(p.relative_to(root)))==sha(p.read_bytes()) for p in files)); c('manifest set',sorted(man['files'])==sorted(str(p.relative_to(root)) for p in files)); c('merkle',man['merkle_root']==merkle(files)); c('source withheld',man.get('engine_withheld') is True and not any(p.suffix=='.py' and 'verify' not in p.name for p in files))
 print(json.dumps({'checks':len(ck),'passed':sum(x['ok'] for x in ck),'failed':fail,'verdict':rows['verdict']},indent=1)); return 0 if not fail else 1
if __name__=='__main__': raise SystemExit(main())
