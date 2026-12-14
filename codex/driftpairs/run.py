from concurrent.futures import ThreadPoolExecutor
import numpy as np,csv
from drift import integrate,load,stokes
from tests import coast
N=4096
SITES={'A':(92.69278,-34.81045),'SE':(92.435,-35.87),'ref':(92.8,-35.6)}
SITES.update({r['n']:(float(r['x']),float(r['y']))for r in csv.DictReader(open('outline.csv'))if r['n'] in ('C4','C5','C6','C7','C8')})
def simulate(grids,wave,dry):
 g,w=grids
 assert np.array_equal(np.isnan(g.values[...,0]),np.isnan(g.values[...,1]))
 assert (np.isnan(g.values[...,0])==np.isnan(g.values[0,...,0])).all()
 wind=dict(weight=0,frac=.012)
 flap=dict(theta=20,extra=.1)
 cases={'flap':flap,'primary':{},'replicate':dict(seed=6371),'wind':wind,'windlow':dict(weight=0,frac=.006),'windhigh':dict(weight=0,frac=.018),'windleft':dict(wind,theta=20),'windright':dict(wind,theta=-20),'current':dict(weight=0),'zero':dict(wave=dry),'K25':dict(k=25),'K400':dict(k=400),'disk25':dict(radius=25),'step3':dict(h=.125),'flap10':dict(flap,theta=10),'flaprotate':dict(flap,rot=20),'flapseed':dict(flap,seed=6371),'flaphalf':dict(flap,extra=.05)}
 def run(name):
  args=dict(wave=wave,weight=1,h=.25,k=100,seed=370732,radius=10)
  args.update(cases[name])
  rng=np.random.default_rng(args['seed']+7)
  angle=rng.uniform(-np.pi,np.pi,N)
  rad=np.sqrt(rng.random(N))*(1000*args.pop('radius'))/111195.0802335329
  arr=[]
  for site,(x,y) in SITES.items():
   xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
   z=integrate(grids,xy,508,[(55.5,-21.1,508)],start=1/72,**args)
   assert np.all(z[:,4]==np.minimum(z[:,5],z[:,6]))
   assert np.isfinite(z[:,:4]).all() and np.isin(z[:,3],[0,1,2]).all()
   if name in ('flap','primary') and site in ('A','SE'):
    expected={'flap':{'A':220,'SE':266},'primary':{'A':6,'SE':5}}
    assert (z[:,4]<=100).sum()==expected[name][site]
   arr.append(z)
  
  return name,np.array(arr)
 data=dict([run('flap')])
 with ThreadPoolExecutor(4)as pool:
  for k,z in pool.map(run,list(cases)[1:]):data[k]=z
 import hashlib
 h=hashlib.sha256()
 for name,z in data.items():
  h.update(z[:,:,:8].copy().tobytes())
  print(name,*[int(sum(coast(y)&(y[:,2]<=365)))for y in z])
 assert h.hexdigest()=='65847c2232de5b09e6f4c6ac2dcedc3b240391e7d72a8288cf4bfbc5f38dcbc3'
 np.savez_compressed('points.npz',**data)
if __name__=='__main__':
 print(SITES)
 simulate(load('ocean.npz'),*stokes())
