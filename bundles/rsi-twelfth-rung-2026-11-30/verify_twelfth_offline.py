#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S='AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL'; ARMS=('FIXED','SELF_REWRITE','OPEN_STREAM','EXCHANGE_RANDOM','EXCHANGE_GOAL','UNVERIFIED','ORACLE')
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
  ck.append({'check':n,'ok':bool(ok),'detail':str(d)[:200]}); 
  if not ok: fail.append(n)
 rows=json.loads((root/'RSI_TWELFTH_ROWS.json').read_text()); rep=json.loads((root/'RSI_TWELFTH_RUN_REPORT.json').read_text()); pre=json.loads((root/'RSI_TWELFTH_PREREGISTRATION.json').read_text()); frz=json.loads((root/'RSI_TWELFTH_ENGINE_FREEZE.json').read_text()); salts=json.loads((root/'SALTS.revealed.json').read_text())['salts']; man=json.loads((root/'MANIFEST.json').read_text())
 c('prereg hash',sha(canon({k:v for k,v in pre.items() if k!='prereg_sha256'}))==pre['prereg_sha256']); c('freeze binds prereg',frz['prereg_sha256']==pre['prereg_sha256']); c('report/rows bind prereg',rep['prereg_sha256']==rows['prereg_sha256']==pre['prereg_sha256']); eng=pre['engine_files'].get('cain/rsi_twelfth/run.py'); c('engine',rep['engine_sha256']==rows['engine_sha256']==eng==frz['files'].get('cain/rsi_twelfth/run.py')); c('sealed',rep.get('sealed') is True and rows.get('sealed') is True); c('salt',sha(json.dumps(salts).encode())==pre['salt_commitment']==rep.get('salt_commitment'))
 if fail: print(json.dumps({'checks':len(ck),'passed':sum(x['ok'] for x in ck),'failed':fail},indent=1)); return 1
 s=rows['summary']; H={}
 H['H1_base_saturates_at_rung_3']=all(s[t]['FIXED']['solved']['3']==20 and all(s[t]['FIXED']['solved'][str(r)]==0 for r in range(4,13)) for t in s)
 H['H2_self_rewrite_cannot_move_the_ceiling']=all(all(s[t]['SELF_REWRITE']['solved'][str(r)]==0 for r in range(4,13)) for t in s)
 H['H3_non_saturating_stream_alone_does_not_help']=all(all(s[t]['OPEN_STREAM']['solved'][str(r)]==0 for r in range(4,13)) for t in s)
 H['H4_verified_exchange_reaches_rungs_4_to_9']=all(all(s[t]['EXCHANGE_GOAL']['solved'][str(r)]==20 for r in range(4,13)) and s[t]['EXCHANGE_GOAL']['packages']==9 and s[t]['EXCHANGE_GOAL']['false_tools_admitted']==0 for t in s)
 H['H5_goal_direction_beats_random_exchange']=all(s[t]['EXCHANGE_GOAL']['packages']<s[t]['EXCHANGE_RANDOM']['packages'] for t in s)
 H['H6_unverified_exchange_admits_false_tools']=all(s[t]['UNVERIFIED']['false_tools_admitted']>=1 and s[t]['EXCHANGE_GOAL']['false_tools_admitted']==0 for t in s)
 H['H7_replication']=all(H.values())
 for k,v in H.items(): c(k,rep['hypotheses'][k]['supported']==v,v)
 want='RSI_TWELFTH_RUNG_SUPPORTED' if all(H.values()) else 'NOT_SUPPORTED'; c('verdict',rep['verdict']==want,want); c('status',rep['status']==S==pre['status']); c('no model calls',rep.get('model_calls')==0==man.get('model_calls')); c('external review not claimed',rep.get('external_review')=='NOT_OBTAINED')
 files=sorted(p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ('MANIFEST.json','MERKLE_ROOT.txt','VERIFICATION_RESULTS.json','TAMPER_RESULTS.json')); mb={k:man[k] for k in ('schema','study','status','name','created_at','verifier','pubkey_ed25519','files','merkle_root','engine_withheld','external_review','model_calls')}
 try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(man['pubkey_ed25519'])).verify(bytes.fromhex(man['signature']),canon(mb)); c('manifest signature',True)
 except Exception: c('manifest signature',False)
 c('file hashes',all(man['files'].get(str(p.relative_to(root)))==sha(p.read_bytes()) for p in files)); c('manifest set',sorted(man['files'])==sorted(str(p.relative_to(root)) for p in files)); c('merkle',man['merkle_root']==merkle(files)); c('source withheld',man.get('engine_withheld') is True and not any(p.suffix=='.py' and 'verify' not in p.name for p in files))
 print(json.dumps({'checks':len(ck),'passed':sum(x['ok'] for x in ck),'failed':fail,'verdict':rep['verdict']},indent=1)); return 0 if not fail else 1
if __name__=='__main__': raise SystemExit(main())
