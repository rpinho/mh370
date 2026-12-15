import gzip,numpy as np,calendar,sys
from pathlib import Path
from fetch import raw,url
lon=10.125+np.arange(460)*.25
lat=-51.875+np.arange(248)*.25
def read(p):
 a=np.frombuffer(gzip.decompress((raw/(p+'.gz')).read_bytes()),'u1').reshape((-1,720,1440))
 return a[:,152:400,40:500].copy()
def load(month):
 nd=calendar.monthrange(2014,month)[1]
 return np.stack([np.concatenate([read(p+f'2014{month:02d}{day:02d}') for p in ('','B')]).reshape(4,5,248,460)for day in range(1,nd+1)])
def decode(t,s,d,r,z):
 ok=(t<=240)&(s<=250)&(d<=240)&(r<=250)&(z<=250)
 speed=.2*s
 ang=np.deg2rad(1.5*d)
 return np.where(ok,speed*np.sin(ang),0),np.where(ok,speed*np.cos(ang),0),ok
def ratio(x,n):
 return np.divide(x,n,where=n>0,out=np.full(x.shape,np.nan,dtype=float))
def summarize(u,v,mask,which='both'):
 # Equal days, equal observations within each day
 n=mask.sum(axis=1,dtype='u1');ok=n>0
 nd=ok.sum(axis=0,dtype='u1');nobs=n.sum(axis=0,dtype='u1')
 blocks=np.stack([ok[:10].sum(axis=0),ok[10:20].sum(axis=0),ok[20:].sum(axis=0)]).astype('u1')
 am=mask[:,::2].sum(axis=(0,1),dtype='u1');pm=mask[:,1::2].sum(axis=(0,1),dtype='u1')
 support=(nd>=len(mask)/2)&(blocks.min(axis=0)>=4)
 if which=='both':support&=(am>=4)&(pm>=4)
 out=dict(days=nd,nobs=nobs,blocks=blocks,am=am,pm=pm)
 for k,w in zip('uv',(u,v)):
  subtotal=np.where(mask,w,0).sum(axis=1)
  daily=subtotal/np.maximum(n,1)
  mean=ratio(daily.sum(axis=0),nd)
  out[k]=np.where(support,mean,np.nan).astype('f4')
  out[k+'_obs']=np.where(support,ratio(subtotal.sum(axis=0),nobs),np.nan).astype('f4')
 return out
def study(month):
 a=load(month);t,s,d,r,z=np.moveaxis(a,2,0)
 u,v,ok=decode(t,s,d,r,z)
 name=f'2014{month:02d}'
 water=np.any(ok,axis=(0,1))
 out=dict(lon=lon,lat=lat,observed=water)
 summaries=[]
 strict=ok&(r==2)
 details=[('strict',strict),('dry',ok&((r==0)|(r==2))),('any',ok)]
 for k,indices in [('metopa',[0,1]),('metopb',[2,3]),('morning',[0,2]),('evening',[1,3])]:
  details.append((k,strict&np.isin(np.arange(4),indices)[None,:,None,None]))
 for label,mask in details:
  x=summarize(u,v,mask,'single' if label in ('morning','evening') else 'both')
  prefix=''if label=='strict'else label+'_'
  for k,w in x.items():
   if label=='strict' or k in {'u','v','days','nobs'}:out[prefix+k]=w
  valid=np.isfinite(x['u'])
  summaries.append(','.join(map(str,[name,label,water.sum(),valid.sum(),round(100*valid.sum()/water.sum(),3),mask.sum(),*np.percentile(x['days'][water],[10,50,90]),*np.percentile(x['nobs'][water],[10,50,90])])))
 # Separate pass composites with reduced support for AM/PM bias diagnostics, excluded from primary
 for label,indices in [('am',[0,2]),('pm',[1,3]),('a',[0,1]),('b',[2,3])]:
  select=strict[:,indices]
  nd=np.any(select,axis=1).sum(axis=0)
  out[label+'_diag_days']=nd.astype('u1')
  n=select.sum(axis=1)
  for k,w in zip('uv',(u,v)):
   daily=np.where(select,w[:,indices],0).sum(axis=1)/np.maximum(n,1)
   out[label+'_diag_'+k]=np.where(nd>=8,ratio(daily.sum(axis=0),nd),np.nan).astype('f4')
 np.savez_compressed(name+'.npz',**out)
 Path(name+'.csv').write_text('month,scenario,observed_cells,supported_cells,percent,passes,d10,d50,d90,n10,n50,n90\n'+'\n'.join(summaries)+'\n')
 print('\n'.join(summaries),flush=True)
if __name__=='__main__':
 for m in (list(map(int,sys.argv[1:])) or [5,3,4,6]):study(m)
