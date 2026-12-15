from acquire import *
import numpy as np,csv,re
i=2014-2003
def decode(y):
 name,url=info(y);p=raw/f'{y}081_pic'
 m=p.with_suffix('.das').read_text()
 for word in ('String product_name "'+name+'"','String temporal_range "8-day"','String platform "Aqua"','String instrument "MODIS"','Int16 valid_min -32500','Int16 valid_max 30000','Int16 _FillValue -32767','Float32 add_offset 0.0649999976','Float32 scale_factor 1.99999999e-06','String units "mol m^-3"'):assert word in m
 h,b=p.with_suffix('.dods').read_bytes().split(b'Data:\n')
 assert name.encode() in h and b'Int16 pic[lat = 48][lon = 120]' in h
 vals=[];offset=0
 for n,k in [(5760,'>i4'),(48,'>f4'),(120,'>f4')]:
  assert (np.frombuffer(b,'>i4',2,offset=offset)==n).all()
  vals.append(np.frombuffer(b,k,n,offset=offset+8).astype(float));offset+=n*4+8
 arr,lat,lon=vals
 assert offset==len(b)
 assert max(abs(lat+37+(np.arange(48)+.5)/24))<1e-5 and max(abs(lon-89-(np.arange(120)+.5)/24))<1.1e-5
 return arr.reshape(48,120)
W=np.outer(-np.diff(np.sin(np.deg2rad(np.linspace(-37,-39,49)))),np.ones(120))
A=np.stack([decode(y) for y in years])
mask=(A>=-32500)&(A<=30000)
ideal=(A+32500)*2e-6
meta=A*1.99999999e-6+.0649999976
v32=(A.astype('f4')*np.float32(.000002)+np.float32(.065)).astype(float)
def means(x=meta,m=mask,w=W):
 z=np.where(m,w,0)
 return (x*z).sum((1,2))/z.sum((1,2))
def summary(name,t):
 refs=np.delete(t,i)
 u=refs[np.isfinite(refs)]
 if not len(u) or not np.isfinite(t[i]):return
 sd=u.std(ddof=1);z=(t[i]-u.mean())/sd
 return dict(name=name,value=t[i],reference_n=len(u),reference_mean=u.mean(),sample_sd=sd,Z=z,Z_pop=(t[i]-u.mean())/u.std(),rank=1+sum(u>t[i])+sum(u==t[i])/2)
def save(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader()
  for row in rows:w.writerow({k:f'{v:.12g}' if isinstance(v,float) else v for k,v in row.items()})
if __name__=='__main__':
 strict=means()
 ylat=37+(np.arange(48)+.5)/24
 w2=W/(1-.00669437999*np.sin(np.deg2rad(ylat[:,None]))**2)**2
 al=mask.all(0);m2=mask&mask[i]
 print('shapes',A.shape,'all common',al.sum(),'area fraction',(W*al).sum()/W.sum())
 print('valid',mask.sum(),'out of range',((A!=-32767)&~mask).sum(),'zeroes',(A==-32500).sum(),'valid nonpositive',((meta<=0)&mask).sum())
 alt={'primary':strict,'ideal':means(ideal),'float32':means(v32),'unweighted':means(w=np.ones_like(W)),'ellipsoid':means(w=w2),'fill_only':means(m=A!=-32767),'positive':means(m=mask&(A>-32500)),'positive32':means(v32,m=mask&(v32>0)),'replace_zero_by_0':means(np.maximum(meta,0)),'zero_fill_bad':means(np.where(mask,meta,0),np.ones_like(mask)),'median':np.nanmedian(np.where(mask,meta,np.nan),axis=(1,2)),'coverage_25':np.where((mask*W).sum((1,2))>.25*W.sum(),strict,np.nan),'coverage_50':np.where((mask*W).sum((1,2))>.50*W.sum(),strict,np.nan),'strict_release':np.where(np.array(years)<=2020,strict,np.nan)}
 if al.any():alt['common']=means(m=mask&al)
 refs=means(m=m2);daily=means(x=np.broadcast_to(meta[i],A.shape),m=m2)
 deltas=daily-refs
 alt['pair_adjusted']=strict[i]-deltas
 for minimum in [10,15,18,20]:
  sub=mask&(mask.sum(0)>=minimum)
  if sub[i].any():alt[f'min{minimum}_years']=means(m=sub)
 results=[summary(k,v) for k,v in alt.items()]
 save('sensitivity',[r for r in results if r is not None])
 rows=[]
 for a,y in enumerate(years):
  rows.append(dict(year=y,valid=mask[a].sum(),percent=100*(W*mask[a]).sum()/W.sum(),fill=(A[a]==-32767).sum(),outside=((A[a]!=-32767)&~mask[a]).sum(),zero=(A[a]==-32500).sum(),mean=strict[a],joint_pts=m2[a].sum(),value_2014_on_joint=daily[a],value_ref_on_joint=refs[a],delta=deltas[a],url=info(y)[1]))
 save('annual',rows)
