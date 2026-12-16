from path import *
import re
from scipy.interpolate import RegularGridInterpolator
@lru_cache(None)
def grid(which):
 s=Path(which+'_hgt.txt').read_text()
 tm,lev,y,x=[np.fromstring(u,sep=',') for u in re.findall(r'\.(?:time|level|lat|lon)\[\d+\]\n([^\n]+)',s)]
 assert list(tm)==[1877466.,1877472.,1877478.]
 z=np.full((len(tm),len(lev),len(y),len(x)),np.nan)
 for i,j,k,r in re.findall(r'^\[(\d+)\]\[(\d+)\]\[(\d+)\], (.+)$',s,re.M):
  z[int(i),int(j),int(k)]=np.fromstring(r,sep=',')
 assert np.isfinite(z).all()
 return RegularGridInterpolator(((tm-tm[1])*3600.+86400.,np.log(lev),y,x),z)
def adjust(p,which):
 z=grid(which)(np.column_stack([p['ts'],np.log(pres(p['h'])/100.),p['lat'],p['lon']]))
 return p|{'h':6356766*z/(6356766-z)}
