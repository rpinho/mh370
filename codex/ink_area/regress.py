from area import *
def read(name):return list(csv.DictReader(open(name+'.csv')))
def verify():
 records=read('offsets')
 assert len(records)==12
 assert all(int(r['dx'])==0 and int(r['dy'])==1 and all(int(r['core_'+s])for s in ['A','B','C','12062']) for r in records)
 z=np.load('auv.npz');left,top,dx,dy=z['grid'];j,x1,x2=z['ranges'].astype(int).T
 close={'A':6.02,'B':4.89,'C':10.88,'12062':5.06,'FE0194':7.91}
 for s in read('sites'):
  if s['site'] not in close:continue
  x=float(s['lon']);y=float(s['lat'])
  # For each occupied interval the closest centre lies at its nearest longitude.
  cols=np.clip(np.rint((x-left)/dx-.5),x1,x2-1)
  lon=left+dx*(cols+.5);lat=top-dy*(j+.5)
  dist=g.inv(np.full_like(lon,x),np.full_like(lat,y),lon,lat)[2].min()/1000
  print(s['site'],dist)
  assert abs(dist-close[s['site']])<.01
 assert 5491+7431+5234-17156==1000
 masks=[r for r in read('area')if r['class']=='union']
 assert len(masks)==3 and all(24000<float(r['km2'])<50000 for r in masks)
if __name__=='__main__':verify()
