from arc import *
T=Transformer.from_crs(4979,4978,always_xy=True)
c=299792.458
def xyz(lon,lat,h):return np.array(T.transform(lon,lat,np.zeros_like(lon)+1000*h)).T/1000
def run():
 R=.5e-6*c*(18400+495679)-np.linalg.norm(gs-sv)
 dist=np.linalg.norm(xyz(lon,-south,12.192)-sv,axis=1);equiv=(dist-R)*2e6/c
 north=equiv[south<0];nh=np.median(north);reg=(south>=25)&(south<=40)
 print('all equivalent us',equiv.min(),equiv.max(),'northmedian',nh,'region',equiv[reg].min(),equiv[reg].max())
 save('source_residuals',[dict(index=i,lon_deg=x,lat_deg=y,range_km=d,model_km=R,roundtrip_timing_difference_us=eq,after_north_median_us=eq-nh)for i,((x,y),d,eq)in enumerate(zip(W,dist,equiv))])
 sec=np.array([18177.5,38051.7,440.])+569/600*np.array([.9,-.9,-49.5])
 X=geo(-grid);h=geo(-grid,h=0);low=geo(-grid,h=10)
 compare=geo(-grid,sv=sec)
 mis=geo(-grid,bto=23000)
 near=geo(-grid,bto=18400+nh)
 for j,a in enumerate(grid):
  x=brentq(lambda v:np.linalg.norm(xyz(v,-a,12.192)-sv)-R,65,116)
  assert abs(x-X[j])<1e-8
 assert np.all(X>low)and np.all(low>h)and np.all(mis>X)
 assert np.max(abs(dx(X,compare)))<.2
 spline=methods(south,lon,grid)['cubic']
 west=dx(spline,X);perp=[];aza=[]
 for i,x in enumerate(spline):
  lat=-grid[i]
  ay=xyz(x,lat,12.192)
  nlon,nlat,_=G.fwd(x,lat,0,100)
  elon,elat,_=G.fwd(x,lat,90,100)
  def unit(v):return v/np.linalg.norm(v)
  a=unit(xyz(nlon,nlat,12.192)-ay);b=unit(xyz(elon,elat,12.192)-ay)
  toward=(sv-ay);az=np.degrees(np.arctan2(toward@b,toward@a))%360
  aza.append(az)
  def dist_along(m):
   ln,lt,_=G.fwd(x,lat,az,m)
   return np.linalg.norm(xyz(ln,lt,12.192)-sv)-R
  perp.append(brentq(dist_along,0,50000)/1000)
 rows=[]
 for j,a in enumerate(grid):
  rows.append(dict(lat_deg=-a,source_spline_deg=spline[j],ecef_12192m_deg=X[j],ecef_10000m_deg=low[j],ecef_0m_deg=h[j],wrong_bto_23000_deg=mis[j],same_lat_ecef_minus_source_km=west[j],ecef_0m_minus_12192m_km=dx(X,h)[j],azimuth_to_satellite_deg=aza[j],distance_to_ecef_along_satellite_bearing_km=perp[j],ephemeris_interp_shift_m=1000*dx(X,compare)[j],north_offset_residual_m=1000*dx(spline,near)[j]))
 save('diagnostic',rows)
 print('low/high',min(west),max(west),min(perp),max(perp),'clock m',max(abs(dx(X,compare)*1000)))
 # Worst-case by triangle inequality independent of cancellation, and Monte Carlo illustration
 rng=np.random.default_rng(6371);n=5000
 pos=np.array([[18177.5,38051.7,440],[18178.4,38050.8,390.5]])
 vel=np.array([[.00160,-.00151,-.08188],[.00150,-.00158,-.08321]])
 e=rng.uniform(-.05,.05,(n,2,3))+pos;f=rng.uniform(-.000005,.000005,(n,2,3))+vel
 t=rng.uniform(568.5,569.5,(n,1))/600
 satellites=(2*t**3-3*t**2+1)*e[:,0]+(-2*t**3+3*t**2)*e[:,1]+600*((t**3-2*t**2+t)*f[:,0]+(t**3-t**2)*f[:,1])
 stations=gs+rng.uniform(-.05,.05,(n,3))
 bias=495679+rng.uniform(-.5,.5,n)
 aircraft=xyz(lon[reg],-south[reg],12.192)
 delta=np.linalg.norm(satellites[:,None,:]-aircraft[None,:,:],axis=-1)+np.linalg.norm(stations-satellites,axis=-1)[:,None]-(.5e-6*c*(18400+bias))[:,None]
 # Bound from Hermite base motion over ±0.5s using triangle inequality on derivative.
 # slope vector ≤ 1.5*norm(p1-p0)/600 + norm(v1)+norm(v0), both speed basis coefficients <=1.
 vmax=1.5*np.linalg.norm(pos[0]-pos[1])/600+sum(np.linalg.norm(v)for v in vel)
 saterr=.5*vmax+np.sqrt(3)*(.05+600*.25*.000005)
 bound=2*saterr+np.sqrt(3)*.05+.5e-6*c*.5
 assert delta.min()>0 and min(dist[reg])-R>bound
 save('rounding',[dict(n=n,bto_us=18400,model_range_km=R,raw_min_difference_km=min(dist[reg])-R,raw_max_difference_km=max(dist[reg])-R,worst_case_rounding_km=bound,sim_min_km=delta.min(),sim_max_km=delta.max(),n_zero_crossing=(delta.min(1)<=0).sum())])
if __name__=='__main__':run()
