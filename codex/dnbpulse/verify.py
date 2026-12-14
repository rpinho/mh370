from statistics import median
from scipy.spatial import cKDTree
import numpy as np
import csv
from gain import check
def score(w):
 x=w.tolist()
 bg=[v for i,row in enumerate(x) for j,v in enumerate(row) if i not in range(3,8) or j not in range(3,8)]
 assert len(bg)==96
 b=median(bg);scale=1.4826*median(abs(v-b) for v in bg)
 return (x[5][5]-b,scale,max(bg)-b,max(x[4][5],x[6][5])-b,x[5][4]-b,x[5][6]-b,max(max(r[3:8]) for r in x[3:8])==x[5][5])
def kept(coords,eligible):
 keys=sorted(eligible,key=lambda k:-eligible[k][0])
 tree=cKDTree(coords[keys])
 reject=set();keep=set()
 for idx,k in enumerate(keys):
  if idx in reject:continue
  keep.add(k)
  reject.update(tree.query_ball_point(coords[k],10,p=np.inf))
 return keep
def main():
 check()
 a=np.load('panels.npz')
 x=a['x'];m=a['meta'];n=a['name'];loc=m[:,:3].copy();loc[:,0]*=10000
 q=np.flatnonzero(n=='peaks')
 assert (x[q]>=0).all() and (x[q]<=4095).all()
 c0=np.flatnonzero(n=='target')[0]
 assert score(x[c0])==(24,2.9652,4,9,-2,-5,True)
 assert np.all(np.max(abs(loc[q]-loc[c0]),axis=1)>10)
 raw={i:score(x[i]) for i in q}
 assert all(v[-1] and v[0]>=15 for v in raw.values())
 print('prefilter peaks',len(q),'zero MAD',sum(v[1]==0 for v in raw.values()))
 for key,lo,hi,mult in [('main',100,4096,20),('15to39',15,40,5)]:
  elig={i:v for i,v in raw.items() if (3<=m[i,1]%16<=12 and lo<=v[0]<hi and v[1]>0 and v[0]>=v[1]*mult and 5*v[2]<=v[0] and 20*v[3]>=3*v[0])}
  obs=kept(loc,elig)
  rows=[r for r in csv.DictReader(open('examples.csv')) if r['group']==key]
  assert obs==set(int(r['id']) for r in rows)
  for r in rows:
   c,_,_,_,l,h,_=raw[int(r['id'])]
   assert c==float(r['center']) and (l,h)==(float(r['L']),float(r['R'])) and abs(float(r['fraction'])-(l+h)/(2*c))<=5.001e-8
  f=[(raw[k][4]+raw[k][5])/(2*raw[k][0]) for k in obs]
  print(key,len(elig),len(obs),min(f),median(f),sum(v<=-.125 for v in f),sum(raw[k][4]<0 and raw[k][5]<0 for k in obs))
 # Independent disjoint selection + deterministic 24 DN profiles
 ids=np.flatnonzero(n=='random');rng=np.random.default_rng(54321)
 pool=sorted(kept(loc,{k:[v] for k,v in zip(ids,rng.random(len(ids)))}))
 picks=rng.choice(pool,4096,replace=False)
 assert not cKDTree(loc[picks]).query_pairs(10,p=np.inf)
 for key,left,right in [('target',-2,-5),('zero',0,0)]:
  selected=0;extreme=0
  for chip in x[picks]:
   chip=chip.copy();chip[5,5]+=24;chip[6,5]+=9;chip[5,4]+=left;chip[5,6]+=right
   c,s,o,b,l,r,top=score(chip)
   if not (top and s>0 and c>=15 and c>=5*s and 5*o<=c and 20*b>=3*c):continue
   selected+=1
   if 24*(l+r)<=-7*c:extreme+=1
  row,=[r for r in csv.DictReader(open('sensitivity.csv')) if r['type']==key and r['input']=='24' and r['selection']=='faint']
  print('injected',key,selected,extreme)
  assert (int(row['accepted']),int(row['mean145']))==(selected,extreme)
if __name__=='__main__':main()
