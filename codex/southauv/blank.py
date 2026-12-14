from pathlib import Path
import os,csv,numpy as np
from scipy.ndimage import label
from pyproj import Geod
root=Path(os.environ['MH_ROOT']).resolve()
src=Path(os.environ.get('MASK_ROOT',root/'southmask')).resolve()
g=Geod(ellps='WGS84')
def read(name):
 with open(name) as f:return list(csv.DictReader(f))
def write(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def blanks():
 a=np.load(src/'display.npz')
 lx,ty,sx,sy,nx,ny=a['ref1']
 rows=[q for q in read(src/'centres.csv')if q['window']=='core']
 x,y=np.array([(float(r['lon']),float(r['lat']))for r in rows]).T
 x0=int((x.min()-lx-.50)/sx);x1=int((x.max()-lx+.50)/sx)
 y0=int((ty-y.max()-.40)/sy);y1=int((ty-y.min()+.40)/sy)
 dt=np.unpackbits(a['mask1'][y0:y1],axis=-1)[:,x0:x1].astype(bool)
 blank,nn=label(~dt,np.ones((3,3)))
 i,j=np.where(blank>0);ids=blank[i,j]
 lon=lx+(x0+j+.5)*sx;lat=ty-(y0+i+.5)*sy
 near=np.zeros(len(i),bool)
 for u,v in zip(x,y):
  cand=(abs(u-lon)<.36)&(abs(v-lat)<.28)&~near
  near[cand]=g.inv(np.full(cand.sum(),u),np.full(cand.sum(),v),lon[cand],lat[cand])[2]<=30000
 for q in read(src/'edges.csv'):assert sum(ids[near]==int(q['group']))==int(q['empty_DT'])
 assert near.sum()==1567
 return j[near]+x0,i[near]+y0,ids[near],a['ref1']
if __name__=='__main__':
 j,i,ids,ref=blanks();np.savez_compressed('blank.npz',j=j,i=i,ids=ids,ref=ref)
