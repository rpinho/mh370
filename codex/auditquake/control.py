import json,numpy as np,pe,csv,os
from multiprocessing import Pool
st=json.load(open('stations.json'))
saved=json.load(open('saved.json'))['C2c_dec2001']
def job(args):
 s,f,v=args
 with np.load(s+('_v1.npz'if v.startswith('orig')else '_v2.npz'))as q:
  e={a:q[a]if q[a].ndim else float(q[a])for a in q}
 if v=='hold':
  k=int(e['tail']);e['zb'][k:]=e['zb'][k-1]
 flat=v in ('origflat','flat');z=st[s]['depth'];rc=e['dist']
 if v.startswith('orig'):
  r,d,m=pe.run_pe(e,float(f),z,flat=flat)
  o=pe.tl_s(r,d,m,rc)
  assert abs(o-saved[f'{s}_{f}Hz']['TL_flat' if flat else 'TL_real'])<1e-6
  return dict(st=s,f=f,v=v,v1=o)
 r,d,m,b=pe.run_pe_full(e,float(f),z,flat=flat)
 a=pe.all_metrics(r,d,m,e['r'],b,rc)
 for metric in ('M1','M2'):
  a[metric+'_20']=pe.metric(r,d,m,e['r'],b,rc,20000,metric)
 assert r[abs(r-rc)<=20000].max()+600<e['r'][int(e['tail'])-1]
 return dict(st=s,f=f,v=v,**a)
def rows():
 vals=list(map(json.loads,open('scores.jsonl')))
 assert len(vals)==20
 res=[]
 for stn in ['HA01','HA08S']:
  for f in (5,15):
   a={d['v']:d for d in vals if d['st']==stn and d['f']==f}
   for v in ('hybrid','hold'):
    q=dict(station=stn,f=f,mode=v,legacy=a['origreal']['v1']-a['origflat']['v1'])
    for key in ('v1','M1','M2','M1_20','M2_20'):q[key]=a[v][key]-a['flat'][key]
    res.append(q)
    print(stn,f,v,[round(x,3)for x in list(q.values())[3:]])
   for key in ('v1','M1_20','M2_20'):assert abs(a['hybrid'][key]-a['hold'][key])<1e-8
 with open('summary.csv','w')as fp:
  w=csv.DictWriter(fp,list(res[0]));w.writeheader();w.writerows(res)
if __name__=='__main__':
 import sys
 if 'check' not in sys.argv:
  with open('scores.jsonl','w')as fp,Pool(int(os.getenv('NPROC','6')))as pool:
   for group in [('origreal','origflat'),('hybrid','flat','hold')]:
    for q in pool.imap_unordered(job,[(s,f,v)for s in ('HA08S','HA01') for f in (15,5)for v in group]):
     print(q['st'],q['f'],q['v'],flush=True);print(json.dumps(q),file=fp,flush=True)
 rows()
