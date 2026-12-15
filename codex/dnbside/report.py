from degrade import *
def calc():
 data=list(csv.DictReader(open('degraded.csv')))
 for row in data:row.update({k:float(x)for k,x in row.items() if k!='name'})
 cases={'all':data,'background':[q for q in data if q['b']<.5],
  'split':[q for q in data if .2<=q['originalRatio']<=.6],
  'darkSplit':[q for q in data if q['b']<.5 and .2<=q['originalRatio']<=.6],
  'fixed':[q for q in data if q['name']=='s_4548']}
 out=[]
 for name,rr in cases.items():
  o=dict(pool=name,templates=len(rr))
  o.update({k:int(sum(q[k]for q in rr))for k in ('n','passN','low','high','both')})
  o.update(medianFlank=np.median([q['flankFraction']for q in rr]),minFlank=min(q['flankFraction']for q in rr))
  out.append(o)
 save('sets',out)
 s=list(csv.DictReader(open('shifts.csv')))
 p=list(csv.DictReader(open('radius.csv')))
 m=list(csv.DictReader(open('fixed.csv')))
 assert len(day)==283 and len(p)==141 and len(s)==132
 assert sum(q['seen']=='1'and q['name'].startswith('s')for q in p)==71
 assert len(data)==50
 assert sum(int(q['N'])for q in s if q['name']=='s_4548')==3961
 assert sum(int(q['seen'])for q in s if q['name']=='s_4548')==0
 assert len([q for q in m if q['name']=='s_4548'and q['top']=='True'and float(q['z'])>80])==9
 assert sum(q['main']=='1'and q['name']=='s_4548'for q in p)==6
 assert all(q['count']=='117'for q in m if q['name']=='s_4548'and q['day']=='59')
 # Check vectorized nearest mask via true ellipsoid all native centers.
 for idx in range(len(day)):
  k=int(kid[idx])
  ds=G.inv(np.full((91,91),x[k]),np.full((91,91),y[k]),X[idx],Y[idx])[2]
  assert np.isclose(delta[idx],ds[45,45])
  if (delta[idx]-ds.min())>0.5: print('nearest sensitivity',idx,labels[k],day[idx],delta[idx],ds.min())
 print('Verified fixed-source, shift, matched and geographic associations.')
if __name__=='__main__':calc()
