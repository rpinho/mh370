from read import *
import functools
dx,dy=np.meshgrid(np.arange(-3,4),np.arange(-3,4))
dx=dx.ravel();dy=dy.ravel()
sep=np.hypot(dx*22.65,dy*27.74)
@functools.lru_cache(None)
def pos(rad):
 i,j=np.where(D<=rad)
 return i,j,i+dy[:,None],j+dx[:,None]
def corr(a,b):
 sub=np.isfinite(a)&np.isfinite(b);n=sub.sum(1)
 a=np.where(sub,a,0);b=np.where(sub,b,0)
 aa=a.sum(1);bb=b.sum(1)
 cross=(a*b).sum(1)*n-aa*bb
 scale=np.sqrt(np.maximum((a*a).sum(1)*n-aa*aa,0)*np.maximum((b*b).sum(1)*n-bb*bb,0))
 return np.divide(cross,scale,out=np.full(len(n),np.nan),where=scale>1e-8),n
def check(a,b,rad=150,ta=None,tb=None,tol=2):
 i,j,k,l=pos(rad);minimum=max(16,int(np.ceil(.35*len(i))))
 src=a[i,j];targets=b[k,l];r,n=corr(src,targets)
 r[n<minimum]=np.nan
 result=dict(reason='overlap',n0=n[24],nb=0,nc=0,ix=np.nan,iy=np.nan,r0=r[24],peak=np.nan,gap=np.nan,hr=np.nan,zero=np.nan,shift=np.nan,resid=np.nan)
 def reject(key):result['reason']=key;return result
 if not np.isfinite(r).any() or not np.isfinite(r[24]):return result
 h=np.nanargmax(r)
 apart=(dx-dx[h])**2+(dy-dy[h])**2>=2
 gap=r[h]-np.nanmax(r[apart]) if np.isfinite(r[apart]).any() else 0.
 result.update(ix=dx[h],iy=dy[h],nb=n[h],gap=gap,peak=r[h])
 m=np.isfinite(src+targets[h]+targets[24])
 result['nc']=m.sum()
 if m.sum()<minimum:return reject('common')
 if ta is not None:
  hr=tb[k[h],l[h]][m]-ta[i,j][m]
  result['hr']=np.median(hr)
  if np.max(abs(hr))>tol:return reject('clock')
 v=src[m];w=targets[h,m];w0=targets[24,m];x=X[i,j][m];y=Y[i,j][m]
 rv=np.corrcoef([v,w,w0])[0]
 _,v0=plane(v,x,y);_,w1=plane(w,x,y)
 res=np.corrcoef(v0,w1)[0,1] if min(np.std(v0),np.std(w1))>1e-7 else np.nan
 result.update(shift=rv[1],zero=rv[2],resid=res)
 if max(abs(dx[h]),abs(dy[h]))>=3:return reject('edge')
 if sep[h]<35:return reject('small')
 if min(rv[1],r[h])<.75:return reject('weak')
 if gap<.025:return reject('alias')
 if rv[1]-rv[2]<.05 or r[h]-r[24]<.05:return reject('zero')
 if not np.isfinite(res) or res<.5:return reject('plane')
 return reject('pass')
def study(d):
 rows=[]
 for mode in ['q5','q4','clear','smooth']:
  s={k:use(v,mode) for k,v in d.items()}
  for tag,start,k in s:
   for lag in range(1,6):
    end=start+lag
    if end>24:continue
    a=(tag,start,k);b=(tag,end,k)
    for rad in ((150,75,100,200) if mode=='q5' else (150,)):
     for tol in ([2,6] if tag=='G' and rad==150 and mode=='q5' else [2]):
      if b not in d:continue
      rows.append(dict(tag=tag,start=start,end=end,slot=k,lag=lag,mode=mode,radius=rad,tol=tol,**check(s[a],s[b],rad,d[a][2],d[b][2],tol)))
 save('pairs',rows)
 from collections import Counter
 for tag in 'AG':
  for rad,mode,tol in [(150,'q5',2),(75,'q5',2),(100,'q5',2),(200,'q5',2),(150,'smooth',2),(150,'q4',2),(150,'clear',2),(150,'q5',6)]:
   z=[r for r in rows if r['tag']==tag and r['mode']==mode and r['radius']==rad and r['tol']==tol]
   if not z:continue
   for l in (3,0):
    v=[a for a in z if l==0 or a['lag']==l]
    print(tag,rad,mode,tol,l,len(v),dict(Counter(a['reason'] for a in v)))
if __name__=='__main__':study(read())
