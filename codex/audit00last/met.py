import re,numpy as np
from functools import lru_cache
from pathlib import Path
from scipy.interpolate import RegularGridInterpolator
K=1852/3600
@lru_cache(None)
def field(product):
 layers=[]
 for name in ('air','uwnd','vwnd','hgt'):
  s=Path(product+'_'+name+'.txt').read_text()
  t,h,y,x=[np.fromstring(u,sep=',') for u in re.findall(r'\.(?:time|level|lat|lon)\[\d+\]\n([^\n]+)',s)]
  assert t.tolist()==[1877466.,1877472.,1877478.] and h.tolist()==[1000.,925.,850.,700.,600.,500.,400.,300.,250.,200.,150.]
  g=np.full((len(t),len(y),len(x),len(h)),np.nan)
  for i,j,k,r in re.findall(r'^\[(\d+)\]\[(\d+)\]\[(\d+)\], (.+)$',s,re.M):
   g[int(i),int(k),:,int(j)]=np.fromstring(r,sep=',')
  assert np.isfinite(g).all()
  layers.append(g)
 data=np.stack(layers,axis=4)
 return RegularGridInterpolator(((t-t[1])*3600+18000,y,x),data),h
def weather(prod,t,x,y,h):
 fn,lev=field(prod)
 d=fn(np.column_stack([t,y,x]))
 heights=d[:,:,3]
 assert np.min(np.diff(heights,axis=1))>0
 j=(h[:,None]>=heights).sum(axis=1)-1
 assert min(j)>=0 and max(j)<len(lev)-1
 i=np.arange(len(j));w=(h-heights[i,j])/(heights[i,j+1]-heights[i,j])
 out=(d[i,j,:3]*(1-w[:,None])+d[i,j+1,:3]*w[:,None]).T
 p=np.exp(np.log(lev[j])*(1-w)+np.log(lev[j+1])*w)
 return np.vstack([out,p])
def kcas(m,p):
 return 340.294*np.sqrt(5*((p/1013.25*((1+.2*m*m)**3.5-1)+1)**(2/7)-1))/K
