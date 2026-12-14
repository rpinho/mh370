from fields import *
from scipy.integrate import solve_ivp
from scipy.ndimage import map_coordinates
def interpolate(grid):
 t,y,x,v=grid
 axes=[np.arange(len(a),dtype=float) for a in (t,y,x)]
 def field(h,p):
  frac=[np.interp(z,a,j,left=np.nan,right=np.nan) for z,a,j in zip((h,p[1],p[0]),(t,y,x),axes)]
  return np.array([map_coordinates(v[...,q],np.array(frac)[:,None],order=1,cval=np.nan)[0]for q in [0,1]])
 return field
def compute(r):
 grid=dict(fields(r))
 w=interpolate(grid.pop('W'))
 out=[]
 for m,rec in grid.items():
  ocean=interpolate(rec)
  def f(t,p):
   u,v=ocean(t,p)+.012*w(t,p)
   north=G.inv(*p,p[0],p[1]+1e-4)[2]
   south=G.inv(*p,p[0],p[1]-1e-4)[2]
   east=G.inv(*p,p[0]+1e-4,p[1])[2]
   return np.array([u/east,v/((north+south)*.5)])*.36
  result=solve_ivp(f,(0.,360.),[float(r['x']),float(r['y'])],method='DOP853',max_step=3.,rtol=2e-9,atol=1e-10)
  assert result.success
  lon,lat=result.y[:,-1]
  row=dict(id=r['id'],model=m,lon=round(lon,9),lat=round(lat,9))
  out.append(row)
 return out
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(2)as pool:
  write('independent',[r for group in pool.map(compute,csv.DictReader(open('cohort.csv')))for r in group])
