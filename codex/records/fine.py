from extract import *
from scipy import ndimage as nd
from test import table
def make():
 ras=[];os.chdir(s)
 ras=[Raster(i,3) for i in range(4)]
 gs=[sh.geometry.shape(json.load(open(k+'.geojson'))['features'][0]['geometry']).buffer(0) for k in ['dt','dh','ph']]
 for g in gs:sh.prepare(g)
 assert gs[2].equals(gs[2].envelope)
 os.chdir(here)
 for k in ('A','W','SE'):
  x,y=sites[k]
  tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',always_xy=True)
  axis=np.arange(-20000,20001,40)
  ll=tr.transform(*np.meshgrid(axis,axis[::-1]),direction='INVERSE')
  sc=[np.zeros_like(ll[0],dtype=bool)]
  for i,r in enumerate(ras):
   z=r.sample(*ll)
   print(k,i,z.min(),z.max(),np.unique(z)[:8])
   sc.append((z>0)&(z!=256))
  ms=[sh.contains_xy(g,*ll) for g in gs]
  np.savez_compressed(f'fine_{k}.npz',axis=axis,pix=np.stack(sc[1:]),ms=np.stack(ms))
def analyze():
 rows=[]
 for k in ('A','W','SE'):
  x,y=sites[k]
  tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',always_xy=True)
  d=np.load(f'fine_{k}.npz')
  axis=d['axis'];pix=d['pix'];ms=d['ms']
  old=pix.any(axis=0)
  for phase,mask in [('image',old),('dt',old|ms[0]),('all',old|ms.any(axis=0))]:
   dist=nd.distance_transform_edt(~mask)*40
   for t in ([k,'B','C'] if k=='A' else [k]):
    u,v=tr.transform(*sites[t]);i=np.argmin(abs(axis-u));j=np.argmin(abs(axis[::-1]-v))
    for skip in (1,3):
     r=dist[::skip,::skip];jj=round(j/skip);ii=round(i/skip)
     def connect(bound):
      lab,n=nd.label(r>bound)
      comp=lab[jj,ii]
      if comp==0:return ''
      return ''.join(dn for dn,edge in zip('NESW',(lab[0,:],lab[:,-1],lab[-1,:],lab[:,0])) if np.any(edge==comp))
     first=connect(0)
     hist={f'edge{b}':connect(b) for b in (200,500,750,1000,1500)}
     if first:
      lo,hi=0.,r[jj,ii]
      for n in range(9):
       mid=(lo+hi)/2
       if connect(mid):lo=mid
       else:hi=mid
     else:lo=0
     rows.append(dict(site=t,layer=phase,step=40*skip,center_m=round(float(r[jj,ii])),open_edges=first,clearance_m=round(float(lo)),**hist))
 table('connectivity.csv',rows)
if __name__=='__main__':
 import sys
 if '--extract' in sys.argv:make()
 analyze()
