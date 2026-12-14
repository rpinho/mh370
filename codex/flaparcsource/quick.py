import numpy as np,json
from scipy.interpolate import PchipInterpolator,CubicSpline,CubicHermiteSpline
from pyproj import Geod
D=json.load(open('raw/arc.json'))
W=np.array(D['features'][0]['geometry']['paths'][0])
G=Geod(ellps='WGS84')
south=-W[:,1];lon=W[:,0];grid=np.arange(25,40.01,.5)
L=np.interp(grid,south,lon);P=PchipInterpolator(south,lon)(grid)
sv=CubicHermiteSpline([0,600],[[18177.5,38051.7,440],[18178.4,38050.8,390.5]],[[.00160,-.00151,-.08188],[.00150,-.00158,-.08321]])(569)
gs=np.array([-2368.8,4881.1,-3342.])
def geo(latdeg,h=12.192,sv=sv,bto=18400):
 a=6378.137;f=1/298.257223563;e2=f*(2-f)
 phi=np.radians(latdeg)
 N=a/(1-e2*np.sin(phi)**2)**.5
 rho=(N+h)*np.cos(phi)
 z=(N*(1-e2)+h)*np.sin(phi)
 rng=299792.458*(bto+495679)*.5e-6-np.linalg.norm(gs-sv)
 arg=(rho*rho+sv[0]**2+sv[1]**2+(sv[2]-z)**2-rng*rng)/(2*rho*np.hypot(*sv[:2]))
 return np.degrees(np.arctan2(sv[1],sv[0])+np.arccos(arg))
def dx(a,b,lat=-grid):return G.inv(a,lat,b,lat)[2]*np.sign(b-a)/1000
if __name__=='__main__':
 print(sv)
 for i,v in enumerate(grid):
  print(v,round(L[i],6),round(P[i],6),round(dx(L,P)[i],3),round(geo(-grid)[i],5),round(dx(P,geo(-grid))[i],3),round(dx(P,geo(-grid,0))[i],3))
