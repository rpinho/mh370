from flow import *
from scipy.integrate import solve_ivp
from scipy.ndimage import map_coordinates
def independent():
 out=[];rng=np.random.default_rng(928)
 # synthetic 15 h maximum shifts of 4096 parallel and meridional displacements
 n=4096;x=rng.uniform(90,95,n);y=rng.uniform(-40,-32,n);h=rng.uniform(.1,15,n)
 p=np.column_stack([x,y]);uv=rng.uniform(-.4,.4,n)
 def east(a):return np.column_stack([uv,np.zeros(n)])
 q=transport(p,np.zeros(n),h,east,None,np.zeros(n),np.zeros(n))
 sx=np.deg2rad(q[:,0]-p[:,0])*6378137*np.cos(np.deg2rad(y))/np.sqrt(1-.00669437999014*np.sin(np.deg2rad(y))**2)
 np.testing.assert_allclose(sx,uv*h*3600,atol=1e-5,rtol=0)
 def north(a):return np.column_stack([np.zeros(n),uv])
 q=transport(p,np.zeros(n),h,north,None,np.zeros(n),np.zeros(n))
 np.testing.assert_allclose(vec(p,q)[:,1]*1000,uv*h*3600,atol=1e-5,rtol=0)
 def stationary(a):return np.zeros((n,2))
 assert np.array_equal(transport(p,np.zeros(n),h,stationary,None,np.zeros(n),np.zeros(n)),p)
 test=list(csv.DictReader(open('tests.csv')))
 for key,g,t,p in read():
  orig=next(k for k in test if (k['id'],k['cycle'])==key)
  # longitude-latitude local distance from independent spherical haversine
  a,b=np.deg2rad(p[[0,-1]])
  d=12742*np.arcsin(np.sqrt(np.sin((b[1]-a[1])/2)**2+np.cos(a[1])*np.cos(b[1])*np.sin((b[0]-a[0])/2)**2))
  assert abs(float(orig['obs'])-d)<.04
  for label,f in [('h',hycom(int(g[0]['time'][8:10]))),('b',bran())]:
   def deriv(u,z):
    uv=[]
    frac=np.array([np.interp(arg,grid,np.arange(len(grid)),left=np.nan,right=np.nan)for arg,grid in zip([u,f.grid[1][0],z[1],z[0]],f.grid)])
    for k in range(2):uv.append(map_coordinates(f.values[...,k],frac[:,None],order=1)[0])
    scale=[G.inv(*z,z[0]+1e-5,z[1])[2],G.inv(*z,z[0],z[1]+1e-5)[2]]
    return .036*np.array(uv)/scale
   calc=solve_ivp(deriv,(t[0],t[-1]),p[0],rtol=1e-10,atol=1e-11,max_step=.1,method='DOP853')
   assert calc.success
   delta=vec(p[[0]],calc.y[:,-1][None])[0]
   discrepancy=norm(delta-[float(orig[label+'e']),float(orig[label+'n'])])
   assert discrepancy<.005
   out.append(dict(id=key[0],cycle=key[1],model=label,km_spherical=d,solver_discrepancy_m=discrepancy*1000))
 write('independent',out)
 # ensure rejected cross-cycle pairs and non-QC fixes absent from paired outputs
 valid={(r['id'],r['cycle'],r['time'])for r in csv.DictReader(open('fixes.csv'))if r['keep']=='1'}
 for r in csv.DictReader(open('pairs.csv')):
  for tag in ('first','last'):assert (r['id'],r['cycle'],r[tag])in valid
  assert 0<float(r['hours'])<15
 print('4096 each east, north and stationary tests passed. No cross-cycle or rejected fixes in pairs.')
if __name__=='__main__':independent()
