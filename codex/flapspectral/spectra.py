from acquire import *
import numpy as np, re,csv,hashlib,warnings
warnings.filterwarnings('ignore',message='All-NaN slice encountered')
yr=np.arange(2003,2025);target=2014-2003
def save(n,rows):
 with open(n+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:'%.11g'%x if isinstance(x,(float,np.floating))else x for k,x in r.items()})
def decode(y,b):
 key=f'Rrs_{b}';name=Path('raw')/f'{y}081_{key}'
 data=name.with_suffix('.dods').read_bytes();h=name.with_suffix('.das').read_text()
 attr=lambda s,k:re.search(r'\s'+k+r' ([^;]+);',s)[1].strip('"')
 prod=uri(y,b,'das').split('/')[-1][:-4]
 assert attr(h,'product_name')==prod and prod.encode()in data[:225]
 d,stream=data.split(b'Data:\n',1)
 assert f'Int16 {key}[lat = 48][lon = 120]'.encode()in d
 assert f'Remote sensing reflectance at {b} nm'in h and attr(h,'units')=='sr^-1'
 sp=attr(h,'processing_version');assert sp.startswith('R2022')
 def take(buf,n,typ):
  assert np.all(np.frombuffer(buf,'>i4',2)==n)
  return np.frombuffer(buf,typ,n,8),buf[8+n*4:]
 z,stream=take(stream,5760,'>i4');lat,stream=take(stream,48,'>f4');lon,stream=take(stream,120,'>f4')
 assert not stream and np.max(abs(lat-(-37-(np.arange(48)+.5)/24)))<3e-5 and np.max(abs(lon-(89+(np.arange(120)+.5)/24)))<3e-5
 assert int(attr(h,'_FillValue'))==-32767 and int(attr(h,'valid_min'))==-30000 and int(attr(h,'valid_max'))==25000
 assert abs(float(attr(h,'scale_factor'))-2e-6)<1e-12 and abs(float(attr(h,'add_offset'))-.05)<1e-8
 assert z.min()>=-32768 and z.max()<=32767
 record=dict(year=y,nm=b,url=uri(y,b,'dods'),sha_dods=hashlib.sha256(data).hexdigest(),sha_das=hashlib.sha256(h.encode()).hexdigest(),version=sp,start=attr(h,'time_coverage_start'),end=attr(h,'time_coverage_end'),fill=(z==-32767).sum(),rejected=((z!=-32767)&((z< -30000)|(z>25000))).sum(),negative_valid=((z>=-30000)&(z< -25000)).sum())
 # Work in exact centered product counts for rank and sign. One unit represents 2e-6 sr^-1.
 return np.where((z>=-30000)&(z<=25000),z+25000,np.nan).reshape(48,120),record
def cube():
 r=[];z=[]
 for y in years:
  for b in waves:
   a,d=decode(y,b);r.append(d);z.append(a)
 save('sources',r)
 return np.array(z).reshape(22,10,48,120)
def summary(z,common=True):
 if common:z=np.where(np.isfinite(z).all(1,keepdims=True),z,np.nan)
 tiles=z.reshape(len(z),10,4,12,10,12).transpose(0,1,2,4,3,5).reshape(len(z),10,40,144)
 ok=np.isfinite(tiles).sum(-1)>=29
 tile=np.where(ok,np.nanmedian(tiles,axis=-1),np.nan)
 cov=np.isfinite(z).mean(axis=(-1,-2));n=ok.sum(-1)
 valid=(cov>=.20)&(n>=20)
 return np.where(valid,np.nanmedian(tile,axis=-1),np.nan),np.where(valid,np.nanmedian(z,axis=(-1,-2)),np.nan),cov,n,tile
def baseline(X):
 med=np.nanmedian(X,axis=-2,keepdims=True)
 sig=1.4826*np.nanmedian(abs(X-med),axis=-2,keepdims=True)
 return med,sig
def calculate(Z,cut=4):
 blue=Z[...,:cut];long=Z[...,cut:];h=np.median(blue,axis=-1)-np.median(long,axis=-1)
 coherent=((blue>0).all(-1)&(long<0).all(-1))|((blue<0).all(-1)&(long>0).all(-1))
 relaxed=(((blue>0).sum(-1)>=cut-1)&((long<0).sum(-1)>=long.shape[-1]-1))|(((blue<0).sum(-1)>=cut-1)&((long>0).sum(-1)>=long.shape[-1]-1))
 return h,coherent,relaxed
def standard(X,kind):
 N=len(X)
 if kind=='all':
  med,sig=baseline(X)
  return np.repeat(med,N,axis=0),np.repeat(sig,N,axis=0)
 ref=np.full_like(X,np.nan);spread=ref.copy()
 for j in range(N):
  w=(abs(yr-yr[j])<=3) if kind=='near'else np.ones(N,bool)
  w[j]=False;w&=np.isfinite(X).all(-1)
  if sum(w)<(6 if kind=='near'else 15):continue
  Y=X[w]
  if kind=='trend':
   V=np.column_stack([np.ones(w.sum()),yr[w]-yr[j]])
   co=np.linalg.lstsq(V,Y, rcond=None)[0]
   ref[j]=co[0];spread[j]=baseline(Y-V@co)[1]
  else:ref[j],spread[j]=baseline(Y)
 return ref,spread
def study():
 z=cube();X,P,C,N,T=summary(z);U=summary(z,False)[0]
 assert np.isfinite(X).all(1).sum()>=18
 R=[];sign=[];stats=[];leave=[]
 for method,Y in [('tile',X),('pixel',P),('separate',U)]:
  for typ in ['all','loo','near','trend']:
   ref,spread=standard(Y,typ)
   Z=(Y-ref)/np.where(spread>0,spread,np.nan)
   h,co,part=calculate(Z);ok=np.isfinite(h)
   for j,y in enumerate(years):
    if not ok[j]:continue
    b=Z[j,:4];r=Z[j,4:]
    sign.append(dict(method=method,reference=typ,year=y,coverage=C[j,0],tiles=N[j,0],signs=''.join('-' if i<0 else '+'if i>0 else '0'for i in Z[j]),blue=np.median(b),long=np.median(r),H=h[j],strict=int(co[j]),relaxed=int(part[j]),absrank=1+np.sum(abs(h)>abs(h[j])),n=sum(ok)))
    for k,w in enumerate(waves):
     R.append(dict(method=method,reference=typ,year=y,nm=w,Rrs=Y[j,k]*2e-6,base=ref[j,k]*2e-6,difference=(Y[j,k]-ref[j,k])*2e-6,pct=(Y[j,k]/ref[j,k]-1)*100 if ref[j,k]>0 else np.nan,Z=Z[j,k]))
   if ok[target]:
    others=ok&(yr!=2014)
    extreme=abs(h)>=abs(h[target])-1e-12
    stats.append(dict(method=method,ref=typ,n=sum(ok),H=h[target],rank=1+sum(abs(h)>abs(h[target])),co=int(co[target]),rel=int(part[target]),others=sum(others),also=sum(co&others),relaxed=sum(part&others),asextreme=sum(extreme&others),strict_extreme=sum(extreme&co&others),relaxed_extreme=sum(extreme&part&others)))
    for k,w in enumerate(waves):
     a,b,c=calculate(np.delete(Z,k,axis=1),4-int(k<4))
     leave.append(dict(method=method,ref=typ,omit=w,H=a[target],rank=1+sum(abs(a)>abs(a[target])),co=int(b[target]),rel=int(c[target])))
 for name,rows in [('spectra',R),('polarity',sign),('counts',stats),('deletion',leave)]:save(name,rows)
 out=[]
 for j,y in enumerate(years):
  if y==2014:continue
  pair=z[[target,j]]
  v,p,c,n,t=summary(np.where(np.isfinite(pair).all(0,keepdims=True),pair,np.nan))
  d=v[0]-v[1]
  ok=np.isfinite(d).all()
  a,b,e=calculate(d)
  out.append(dict(year=y,coverage=c[0,0],tiles=n[0,0],usable=int(ok),strict=int(b)if ok else np.nan,relaxed=int(e)if ok else np.nan,signs=''.join('-'if x<0 else '+'if x>0 else '0'for x in d)if ok else 'NA'))
 save('overlap',out)
 save('coverage',[dict(year=y,coverage=C[i,0],tiles=N[i,0],passgate=int(np.isfinite(X[i]).all()))for i,y in enumerate(years)])
if __name__=='__main__':study()
