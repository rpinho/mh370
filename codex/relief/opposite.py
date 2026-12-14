import csv
from line import *
from extract import sites
from pyproj import Geod,Transformer
def tally(a,b,ok,H):
 return [ok.sum(),np.sum(ok&(a>H)),np.sum(ok&(b>H)),np.sum(ok&(a>H)&(b>H))]
rng=np.random.default_rng(2004)
a=rng.uniform(60,100,4096);b=rng.uniform(100.01,400,4096);good=np.ones_like(a,dtype=bool)
assert tally(a,b,good,100)==[4096,0,4096,0] and tally(b,b,good,100)==[4096]*4
assert tally(b,a,good,100)==[4096,4096,0,0]
z=np.zeros((3,15));z[:,[4,10]]=52
for target in [0,2,57]:
 assert np.allclose(horizon(z,7.,1.,np.array([1.,13.]),1.,target),max(104-target,0))
g=Geod(ellps='WGS84');tr=Transformer.from_crs(4326,3857,always_xy=True)
src=np.load('local.npz')
az=np.tile(np.arange(360),25);rr=np.repeat(np.arange(400,1001,25),360)
with open('paired.csv','w')as f:
 w=csv.writer(f);w.writerow('site spacing altitude target slant n side1 side2 both'.split())
 for key,p in sites().items():
  x0,y0,s=src[key+'info'];z=src[key]
  def grid(pt):
   X,Y=tr.transform(*pt);return (X-x0)/s,(y0-Y)/s
  x,y=grid(p);u,v=grid(g.fwd(*np.broadcast_arrays(*p,az,rr))[:2])
  ground=bed(z,u,v)-bed(z,np.array(x),np.array(y))
  for target in [0,2]:
   h=horizon(z,x,y,u,v,target)
   assert np.isfinite(h).all()
   if target==0:baseline=h
   else:assert np.max(h-baseline)<1e-5
   for spacing in (1700,1400):
    idx=np.where((az<180)&(spacing-rr<=1000))[0]
    rev=(spacing-rr[idx]-400)//25*360+az[idx]+180
    assert (rr[idx]+rr[rev]==spacing).all() and (az[rev]-az[idx]==180).all()
    for alt in [50,100,150]:
     slant=np.hypot(rr,ground+alt-target)
     for sl in [0,1]:
      good=(np.maximum(slant[idx],slant[rev])<=1000) if sl else np.ones(len(idx),bool)
      w.writerow([key,spacing,alt,target,sl,*tally(h[idx],h[rev],good,alt)])
