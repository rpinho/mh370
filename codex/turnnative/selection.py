import csv,numpy as np
from pyproj import Geod
def choose(r,ref):
 g=Geod(ellps='WGS84');ll=np.array([[float(a['lon']),float(a['lat'])] for a in r])
 blank=[i for i,a in enumerate(r)if a['display']=='0']
 assert len(r)==420 and len(blank)==50
 alt=[]
 for i in blank:
  allowed=[]
  for j,b in enumerate(r):
   if b['mode']!=r[i]['mode'] or not int(b['display']):continue
   if any(L<=ll[j,0]<L+w*dx and T-h*dy<ll[j,1]<=T for L,T,dx,dy,w,h in ref[2:]):continue
   allowed.append(j)
  t=g.inv(*np.broadcast_to(ll[i],(len(allowed),2)).T,*ll[allowed].T)[2]
  alt.append(allowed[np.argmin(t)])
 ids=blank+sorted(set(alt))
 return blank,alt,ids,ll
def tiles(ids,ll,meta):
 L,T,dx,dy,w,h=meta
 xy=np.floor((ll[ids]-[L,T])/[dx,-dy]).astype(int)
 out=set()
 for j,(x,y) in enumerate(xy):
  pad=270 if j<50 else 15
  assert pad<=x<w-pad and pad<=y<h-pad
  for i in range((x-pad)//512,(x+pad)//512+1):
   for k in range((y-pad)//512,(y+pad)//512+1):
    out.add(k*int((w+511)//512)+i)
 return sorted(out)
