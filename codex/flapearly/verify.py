import math,struct,statistics
from reduce import *
def checked():
 raw={(int(r['year']),int(r['doy'])):r for r in csv.DictReader(open('weekly.csv')) if r['minimum']=='0.2'and r['box']=='center'}
 coeff=struct.unpack('>f',struct.pack('>f',.2))[0]
 B=[]
 for y in years:
  z=[]
  for d in doys:
   r=raw[y,d]
   a=datetime.datetime.strptime('%d%03d'%(y,d),'%Y%j').date()
   assert a.isoformat()==r['start']and (a+datetime.timedelta(days=7)).isoformat()==r['end']
   b=Path('raw/%d_%03d.dods'%(y,d)).read_bytes().partition(b'Data:\n')[2]
   code=struct.unpack_from('>ii',b,0);assert code==(51840,51840)
   mat=struct.unpack_from('>51840i',b,8)
   lat=struct.unpack_from('>144f',b,8+51840*4+8)
   lon=struct.unpack_from('>360f',b,8+51840*4+8+144*4+8)
   tiles=[[] for i in range(40)];allvals=[]
   for i,phi in enumerate(lat):
    if not -39<phi<-37:continue
    for j,lam in enumerate(lon):
     if not 89<lam<94:continue
     p=mat[360*i+j]
     if p<=-32000 or p>-27000:continue
     obs=math.log(6400+p*coeff)
     allvals.append(obs)
     tiles[int((phi+39)*2)*10+int((lam-89)*2)].append(obs)
   good=[statistics.median(t)for t in tiles if len(t)>=29]
   assert len(good)==int(r['tiles'])and abs(len(allvals)/5760-float(r['coverage']))<1e-9
   if len(good)>=20 and len(allvals)>=1152:
    v=statistics.median(good);assert abs(math.exp(v)-float(r['mgm3']))<1e-6
    assert abs(math.exp(statistics.median(allvals))-float(r['pixel']))<1e-6
   else:v=math.nan;assert r['mgm3']=='nan'
   z.append(v)
  B.append(z)
 B=np.array(B);week=[statistics.median(x[np.isfinite(x)])for x in B.T]
 v=[statistics.median(x[~np.isnan(x)])for x in B-week]
 true=sorted(v,reverse=True).index(v[target])+1
 assert true==2 and abs(math.exp(v[target])-1.204132874)<1e-8
 out=[]
 for tag,indices in [('pre_target',np.arange(12)),('revision0',np.arange(18)),('full',np.arange(22)),('later_window',np.arange(4,22))]:
  Y=B[indices]
  values=np.nanmedian(Y-np.nanmedian(Y,axis=0),axis=1)
  l=target-indices[0]
  out.append(dict(group=tag,years=len(indices),rank=1+np.sum(values>values[l]),ratio=np.exp(values[l])))
 save('versions',out)
 return B
def independent_masks():
 g=retrieve();x=subset(g,'center')
 assert np.isnan(x[g[:,:,48:96,120:240]==-32767]).all()
 rng=np.random.default_rng(12871)
 # Tile drop-out using observed peer-year pixel masks, pretabulate all 22×22 pairwise intersections.
 masks=[]
 for peer in x:
  m=summarize(np.where(np.isfinite(peer),x,np.nan))[0]
  masks.append(m)
 masks=np.array(masks)
 assert np.allclose(masks[np.arange(22),np.arange(22)],summarize(x)[0],equal_nan=True)
 return masks
def gate(Y):
 def compute(Y):
  keep=np.isfinite(Y).sum(1)>=15
  diff=np.where(keep[:,None,:],Y-np.nanmedian(Y,axis=1,keepdims=True),np.nan)
  count=np.isfinite(diff).sum(2)
  return np.where(count>=6,np.nanmedian(diff,axis=2),np.nan),diff,count
 def place(v):
  r=1+np.sum(v>v[:,0,None],axis=1)
  ok=np.isfinite(v[:,0])&(np.isfinite(v).sum(1)>=18)
  return np.where(ok,r,np.nan)
 v,d,c=compute(Y)
 r=place(v)
 alt=np.array([place(np.where(c-np.isfinite(d[:,:,j]).astype(int)>=5,np.nanmedian(np.delete(d,j,axis=2),axis=2),np.nan))for j in range(8)])
 return r,np.nanmax(alt,axis=0),np.isfinite(alt).all(axis=0)
def trials(X,U):
 rng=np.random.default_rng(128714)
 N=8192;out=[]
 lookup=np.array([np.roll(np.arange(22),-i)for i in range(22)])
 for label in ['resample_season','shuffled_weeks','peer_masks','2014_masks']:
  who=rng.integers(22,size=N)if label!='2014_masks'else np.repeat(target,N)
  masked=U[rng.integers(22,size=(N,8)),who[:,None],np.arange(8)]
  order=lookup[who]
  y=X[order].copy()
  if label=='shuffled_weeks':
   # independent permutations by date, identical weekly distribution
   y=X[rng.random((N,22,8)).argsort(axis=1),np.arange(8)]
  if 'masks'in label:y[:,0,:]=masked
  for factor in (1.,1.2,1.5):
   if label=='2014_masks'and factor!=1.:continue
   z=y.copy();z[:,0]+=np.log(factor)
   p,q,full=gate(z)
   m=full&np.isfinite(p)
   out.append(dict(test=label,factor=factor,n=N,eligible=m.sum(),top2=(p[m]<=2).mean(),stable_rank=(np.maximum(p[m],q[m])<=2).mean(),p10=np.nanquantile(p,.1),median=np.nanmedian(p),p90=np.nanquantile(p,.9)))
 save('nulls',out)
 # Explicit whole-week labels, not Monte Carlo
 w=[]
 for j in range(22):
  t,p,ok=gate(X[lookup[j]][None])
  assert ok[0];w.append(dict(year=2003+j,rank=t[0],worst=p[0],top2=int(max(t[0],p[0])<=2)))
 save('pseudotarget',w)
 assert w[target]['worst']==3
if __name__=='__main__':
 X=checked();U=independent_masks();trials(X,U)
