from axes import *
from pyproj import Geod
import csv,json
g=Geod(ellps='WGS84')
data=np.load('auv.npz')
x0,y0,u,v=data['grid']; Y,L,R=data['ranges'].astype(int).T
def patches(x,y):
 j=int((y0-y)//v);i=int((x-x0)//u)
 dx=g.inv(x,y,x+u,y)[2];dy=g.inv(x,y,x,y-v)[2]
 n=int(30000/min(dx,dy))+35
 z=np.zeros((n*2+1,n*2+1),bool)
 for row,l,r in zip(*[a[(abs(Y-j)<=n)&(R>i-n)&(L<=i+n)] for a in (Y,L,R)]):
  z[n+row-j,max(0,n+l-i):n+r-i]=True
 return local(z,dx,dy)
def run(f,t):
 p=f['properties'];h=p['HEADING_D']
 if not h:
  for k in (5,10,15,20,30):t.writerow([p["CONTACT_RE"],0,k,"",0,*[np.nan,0]*3])
  return
 r=patches(*f['geometry']['coordinates'])
 for k in (5,10,15,20,30):
  if r is None:
   t.writerow([p["CONTACT_RE"],int("hugin" in p["ACOUSTIC_S"].lower()),k,h%180,0,*[np.nan,0]*3]);continue
  d,q=r;ok=d<1000*k
  t.writerow([p['CONTACT_RE'],int('hugin' in p['ACOUSTIC_S'].lower()),k,h%180 if h>0 else '',ok.sum(),*[round(float(z),5)for a in q for z in mean(a[ok])]])
with open('fit.csv','w')as f:
 w=csv.writer(f);w.writerow('site hugin km heading n narrow r1 broad r2 fit r3'.split())
 for ft in json.load(open('p2.geojson'))['features']:run(ft,w)
 run(dict(properties=dict(HEADING_D=-1,CONTACT_RE='13102',ACOUSTIC_S=''),geometry=dict(coordinates=[92.40658142440816,-34.95072296557986])),w)
