from archive import *
import warnings
from itertools import groupby
warnings.filterwarnings('ignore',message='All-NaN slice encountered')
boxes={'center':(48,120),'west':(48,0),'east':(48,240),'north':(0,120),'south':(96,120)}
target=2014-2003
def subset(cube,label):
 i,j=boxes[label]
 z=cube[:,:,i:i+48,j:j+120]
 phot=z.astype(float)*float(np.float32(.2))+6400.
 return np.log(np.where((z>=-32000)&(z<=-27000)&(phot>0),phot,np.nan))
def summarize(log,f=.20):
 shp=log.shape[:-2]
 tile=log.reshape(*shp,4,12,10,12).swapaxes(-3,-2).reshape(*shp,40,144)
 present=np.isfinite(tile)
 good=present.sum(-1)>=np.ceil(f*144)
 cover=present.mean(axis=(-1,-2))
 med=np.nanmedian(tile,axis=-1)
 tiled=np.nanmedian(np.where(good,med,np.nan),axis=-1)
 pixel=np.nanmedian(tile,axis=(-1,-2))
 gate=(good.sum(-1)>=20)&(cover>=f)
 return np.where(gate,tiled,np.nan),np.where(gate,pixel,np.nan),cover,good.sum(-1)
def rank(x):
 ok=np.isfinite(x)
 return np.where(ok,1+np.sum(x[:,None,:]>x[None,:,:],axis=0),np.nan)
def center(y):
 eligible=np.isfinite(y).sum(0)>=15
 return np.where(eligible,y-np.nanmedian(y,axis=0),np.nan)
def slope(x):
 a=np.flatnonzero(np.isfinite(x))
 return np.median([(x[j]-x[i])/(j-i) for i in a for j in a if j>i]) if len(a)>=6 else np.nan
def series(y,omit=-1):
 v=center(y)
 if omit>=0:v[:,omit]=np.nan
 count=np.isfinite(v).sum(1)
 return np.where(count>=(6 if omit<0 else 5),np.nanmedian(v,axis=1),np.nan)
def reduce(y):
 v=center(y);valid=np.isfinite(v)
 weekly=rank(v);high=weekly<=np.ceil(valid.sum(0)/4)
 run=np.array([max([len(list(g))for k,g in groupby(q)if k]or[0])for q in high])
 run=np.where(valid.sum(1)>=6,run,np.nan)
 late=np.where((valid[:,:4].sum(1)>=3)&(valid[:,4:].sum(1)>=3),np.nanmedian(v[:,4:],axis=1)-np.nanmedian(v[:,:4],axis=1),np.nan)
 return dict(level=series(y),late=late,slope=np.array([slope(x)for x in v]),run=run)
def metrics(series0):
 v=reduce(series0)
 return {k:(b,rank(b[:,None])[:,0],np.isfinite(b).sum())for k,b in v.items()}
def run():
 cube=retrieve();raw=[];annual=[];score=[];pair=[];sens=[]
 for f in [.2,.1]:
  orig=subset(cube,'center')
  base=summarize(orig,f)[0]
  for label in boxes:
   x=subset(cube,label)
   tile,px,cov,n=summarize(x,f)
   weekly=rank(tile)
   for i,y in enumerate(years):
    for j,d in enumerate(doys):
     a,b=dates(y,d);q=tile[i,j];ok=np.isfinite(tile[:,j]);nc=ok.sum()
     raw.append(dict(minimum=f,box=label,year=y,doy=d,start=a,end=b,coverage=cov[i,j],tiles=n[i,j],mgm3=np.exp(q),pixel=np.exp(px[i,j]),climate=np.exp(np.nanmedian(tile[:,j])),rank=weekly[i,j],n=nc,ties=np.sum(tile[:,j]==q),pct=(nc-weekly[i,j])*100/(nc-1)if nc>1 else np.nan))
   for test,data in [('tile',tile),('pixel',px),('difference',base-tile)]:
    if test=='difference'and label=='center':continue
    vals=metrics(data)
    for k,(v,rk,nc) in vals.items():
     for i,y in enumerate(years):
      rec=dict(minimum=f,box=label,method=test,stat=k,year=y,weeks=int(np.sum(np.isfinite(center(data)[i]))),value=v[i],ratio=np.exp(v[i])if k!='run'else np.nan,rank=rk[i],n=nc)
      annual.append(rec)
      if i==target:score.append(rec)
   if label!='center':continue
   for omit in range(8):
    v=series(tile,omit)
    sens.append(dict(minimum=f,omit=1+8*omit,n=np.isfinite(v).sum(),ratio=np.exp(v[target]),rank=rank(v[:,None])[target,0]))
   for i,y in enumerate(years):
    if i==target:continue
    z=np.isfinite(x[i])&np.isfinite(x[target])
    m=np.where(z,x[target],np.nan);r=np.where(z,x[i],np.nan)
    a,b,c,njoint=summarize(m,f)
    q=summarize(r,f)[0]
    days=np.isfinite(a-q).sum()
    pair.append(dict(minimum=f,year=y,weeks=days,ratio=np.exp(np.nanmedian(a-q))if days>=6 else np.nan,median_cover=np.median(c),mean_tiles=np.mean(njoint)))
 for nm,rows in [('weekly',raw),('annual',annual),('score',score),('paired',pair),('deletion',sens)]:save(nm,rows)
if __name__=='__main__':run()
