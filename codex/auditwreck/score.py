"""Masked paired-return test. Reads only anonymous arrays."""
import numpy as np
from scipy import ndimage as nd
from scipy.signal import fftconvolve
from pathlib import Path
import csv
C=220
Y,X=np.mgrid[-C:C+1,-C:C+1]
R=np.hypot(Y,X)*5
disk=np.hypot(*np.mgrid[-20:21,-20:21])<=20
def valid(z):
 return (z>=0)&(nd.maximum_filter(z,5)!=nd.minimum_filter(z,5))
def band(z):
 m=valid(z)&(R>150)
 def smooth(t):
  w=nd.gaussian_filter(m.astype(float),t)
  return nd.gaussian_filter(np.where(m,z,0.),t)/np.maximum(w,1.e-9),w
 a,wa=smooth(2);b,wb=smooth(7)
 return a-b,m&(wa>.7)&(wb>.6)
def correlate(a,b,rmin,rmax):
 av,am=a;bv,bm=b
 ann=(R>=rmin)&(R<=rmax)
 ma=(am&ann)*1.;mb=bm*1.
 def cc(u,v):
  return fftconvolve(v,u[::-1,::-1],mode='same')[C-20:C+21,C-20:C+21]
 n=np.rint(cc(ma,mb))
 sa,sb=cc(ma*av,mb),cc(ma,mb*bv)
 va,vb=cc(ma*av**2,mb),cc(ma,mb*bv**2)
 cross=cc(ma*av,mb*bv)
 den=np.sqrt(np.maximum(0,n*va-sa**2)*np.maximum(0,n*vb-sb**2))
 corr=(n*cross-sa*sb)/np.maximum(1.e-8,den)
 support=n/ann.sum()
 eligible=disk&(support>=.25)&(den>1.e-6)
 corr[~eligible]=np.nan
 pos=np.unravel_index(np.nanargmax(corr),corr.shape) if eligible.any() else (20,20)
 return corr,support,pos
def contrast(z):
 m=valid(z);a=np.where(m,z,0.)
 def box(x,n):return nd.uniform_filter(x.astype(float),n)*n**2
 def ring(x):return box(x,51)-box(x,15)
 n=ring(m);cnt=box(m,3)
 avg=ring(a)/np.maximum(n,1)
 sd=np.sqrt(np.maximum(16,ring(a*a)/np.maximum(n,1)-avg**2))
 score=(box(a,3)/np.maximum(1,cnt)-avg)/sd
 score[~m|(cnt<7.99)|(n<.4*(51**2-15**2))]=np.nan
 return score
def peak(z,i,j,k):
 a=z[i-k:i+k+1,j-k:j+k+1].copy()
 inside=np.hypot(*np.mgrid[-k:k+1,-k:k+1])<=k
 a[~inside]=np.nan
 fraction=np.isfinite(a).sum()/inside.sum()
 if not fraction:return np.nan,0.,i,j
 u,v=np.unravel_index(np.nanargmax(a),a.shape)
 return a[u,v],fraction,i+u-k,j+v-k
def pair(s,mask,i,j):
 peak2,f,y,x=peak(s,i,j,8)
 ranks=[]
 labels,_=nd.label(mask)
 comp=labels[y,x]
 for u in range(-125,126,25):
  for v in range(-125,126,25):
   if 40<=np.hypot(u,v)<=130:
    q,g,r,c=peak(s,i+u,j+v,8)
    if comp and labels[r,c]==comp and g>=.6 and abs(g-f)<=.25:ranks.append(q)
 ge=sum(q>=peak2 for q in ranks)
 return dict(second=peak2,coverage=f,residual_m=5*np.hypot(y-i,x-j) if f else np.nan,
             comparisons=len(ranks),as_high=ge,tail=(ge+1)/(1+len(ranks)) if ranks else np.nan)
def run(file):
 a,b=np.load(file).astype(float)
 aa,bb=band(a),band(b)
 tr,tn,t=correlate(aa,bb,450,800)
 val,vn,h=correlate(aa,bb,200,350)
 dy,dx=np.array(t)-20
 delta=5*np.linalg.norm(np.array(t)-h) if np.isfinite(val[h]) and np.isfinite(tr[t]) else np.nan
 aligned=bool(tr[t]>=.20 and val[t]>=.15 and delta<=25 and np.hypot(dx,dy)<20)
 v,f,i,j=peak(contrast(a),C,C,9)
 s=contrast(b);m=valid(b)
 data=pair(s,m,i+dy,j+dx)
 base=pair(s,m,i,j)
 test=bool(data['second']>=2.5 and v>=2.5 and f>=.60 and data['coverage']>=.60 and data['comparisons']>=20 and data['tail']<=.05)
 return dict(id=file.stem,train_r=tr[t],train_fraction=tn[t],east_m=dx*5,north_m=-dy*5,
             check_r=val[t],check_fraction=vn[t],check_best=val[h],check_east_m=(h[1]-20)*5,
             check_north_m=(20-h[0])*5,disagreement_m=delta,aligned=aligned,
             first=v,first_fraction=f,first_east_m=(j-C)*5,first_north_m=(C-i)*5,
             **data,**{'zero_'+k:w for k,w in base.items()},contrast_rank_pass=test,repeat=test and aligned)
if __name__=='__main__':
 rows=[run(f) for f in sorted(Path('masked').glob('*.npy'))]
 with open('masked.csv','w') as out:
  writer=csv.DictWriter(out,fieldnames=list(rows[0]));writer.writeheader()
  for r in rows:writer.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in r.items()})
