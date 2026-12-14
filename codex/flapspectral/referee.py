import math,struct,statistics,itertools
from spectra import *
def independent(X):
 # No numpy reshaping or vector statistics here: group by actual center coordinates.
 med=statistics.median
 yy=[]
 for i,y in enumerate(years):
  center=datetime.datetime.strptime(f'{y}081','%Y%j')
  a=[]
  for b in waves:
   buf=Path(f'raw/{y}081_Rrs_{b}.dods').read_bytes()
   assert center.strftime('%Y%m%d').encode()in buf[:230]
   v=buf.partition(b'Data:\n')[-1]
   mat=struct.unpack_from('>5760i',v,8);a.append(mat)
   lat=struct.unpack_from('>48f',v,5760*4+16)
   lon=struct.unpack_from('>120f',v,5808*4+24)
  groups=[[] for _ in range(40)]
  for idx,r in enumerate(zip(*a)):
   if min(r)<-30000 or max(r)>25000:continue
   t=int((lat[idx//120]+39)*2)*10+int((lon[idx%120]-89)*2)
   groups[t].append(r)
  blocks=[g for g in groups if len(g)>=29]
  if len(blocks)<20 or sum(map(len,groups))<1152:
   assert not np.isfinite(X[i]).any() and y==2020
   continue
  obs=[med([med([r[k]for r in g])for g in blocks])+25000 for k in range(10)]
  assert list(X[i])==obs
  yy.append((y,obs))
 mids=[med(a)for a in zip(*(q for y,q in yy))]
 orient=lambda x:1 if x>0 else (-1 if x<0 else 0)
 codes=[(y,[orient(a-m) for a,m in zip(q,mids)])for y,q in yy]
 assert [y for y,c in codes if c==[-1]*4+[1]*6]==[2010,2014]
 assert [y for y,c in codes if c==[1]*4+[-1]*6]==[2006]
 assert len(yy)==21
def dominance(z,X):
 common=np.isfinite(X).all(1)
 results=[]
 for j,y in enumerate(years):
  if not common[j]:continue
  a,b=0,0;near=[]
  for k,x in enumerate(years):
   if not common[k]or x==y:continue
   pair=z[[j,k]]
   y0=summary(np.where(np.isfinite(pair).all(0,keepdims=True),pair,np.nan))[0]
   p,q=y0[0]-y0[1],X[j]-X[k]
   test=np.r_[-np.ones(4),np.ones(6)]
   s=lambda v:int(np.all(v*test>0))-int(np.all(v*test<0))
   if s(q)>0:a+=1
   elif s(q)<0:b+=1
   if 0<abs(y-x)<=3:near.append(s(p)if np.isfinite(p).all()else np.nan)
  results.append(dict(year=y,peers=sum(common)-1,below_blue_above_long=a,above_blue_below_long=b,n_complete=int(np.isfinite(near).sum()),six=(sum(near)/6 if len(near)==6 and np.isfinite(near).all() and abs(sum(near))==6 else (0 if len(near)==6 and np.isfinite(near).all()else np.nan)),draws=math.comb(a,6)+math.comb(b,6),possible=math.comb(sum(common)-1,6)))
 save('dominance',results)
def blocks(T,X):
 mask=np.isfinite(X).all(axis=1)
 t0=int(sum(mask[:target]));S=T[mask]
 rng=np.random.default_rng(88493);out=[]
 for mode in ['tile','column','row']:
  rows=[]
  for repeat in range(64):
   # Shared block indices preserve spatial and spectral phase for all years.
   if mode=='column':i=(10*np.arange(4)+rng.integers(10,size=(64,10,1))).reshape(64,40)
   elif mode=='row':i=(10*rng.integers(4,size=(64,4,1))+np.arange(10)).reshape(64,40)
   else:i=rng.integers(40,size=(64,40))
   v=S[:,:,i].transpose(2,0,1,3)
   Y=np.nanmedian(v,axis=-1)
   med,sig=baseline(Y)
   ok=(np.isfinite(Y).all((1,2)))&(sig>0).all((1,2))&(np.isfinite(v[:,:,:1,:]).sum(axis=3)>=20).all((1,2))
   Z=(Y[ok]-med[ok])/sig[ok];h,c,p=calculate(Z)
   r=1+(abs(h)>abs(h[:,t0,None])).sum(axis=1)
   rows.extend(zip(h[:,t0],c[:,t0],p[:,t0],r))
  h,c,p,r=np.array(rows).T
  out.append(dict(mode=mode,draws=4096,n=len(r),strict=c.mean(),relaxed=p.mean(),first=(r==1).mean(),strict_first=((r==1)&(c==1)).mean(),h10=np.quantile(h,.1),h90=np.quantile(h,.9),r90=np.quantile(r,.9)))
 save('blocks',out)
def resample(X):
 Y=X[np.isfinite(X).all(1)]
 med,sig=baseline(Y);Z=(Y-med)/sig;v=np.r_[-np.ones(4),np.ones(6)]
 h,c,p=calculate(Z);maxabs=max(abs(h));assert c.sum()==3
 rng=np.random.default_rng(15771);n=32768;idx=rng.integers(len(Z),size=n)
 sgn=rng.choice([-1,1],size=(n,1));out=[]
 for amp in (0.,1.,2.,4.):
  for name,q in [('fixed',v),('common',np.ones(10))]:
   z=Z[idx]+sgn*amp*q
   a,b,d=calculate(z)
   assert np.max(abs(a-h[idx]-sgn[:,0]*amp*(-2 if name=='fixed'else 0)))<1.e-10
   rev,bc,dc=calculate(-z);assert np.allclose(a,-rev) and (bc==b).all()and(dc==d).all()
   out.append(dict(test=name,amount=amp,n=n,strict=b.mean(),relaxed=d.mean(),strict_extreme=(b&(abs(a)>=maxabs)).mean(),recovered=(b&(abs(a)>=maxabs)&(a*sgn[:,0]<0)).mean()))
 save('resampling',out)
 corr=np.corrcoef(Y.T)
 save('correlations',[dict(first=a,second=b,r=corr[i,j])for i,a in enumerate(waves)for j,b in enumerate(waves)if i<j])
def main():
 z=cube();X,P,C,n,T=summary(z);independent(X)
 dominance(z,X);resample(X);blocks(T,X)
if __name__=='__main__':main()
