# Independent of terrain-grid binning, scipy and study geometry helpers.
import numpy as np,csv
R=6371.0088
data=dict(np.load('detail.npz'))
def edge(y,r):
 # east envelope of spherical disks around all arc samples intersecting this parallel
 a,b=np.radians(data['lat']),np.radians(data['lon'])
 angle=r*1.852/R
 c=(np.cos(angle)-np.sin(y[:,None])*np.sin(a))/(np.cos(y[:,None])*np.cos(a))
 return np.degrees(np.max(np.where(c<=1,b+np.arccos(np.clip(c,-1.,1.)),-np.inf),axis=1))
def count(j):
 a,_,c,_,e,f=data['affine%d'%j]
 h,w=data['mask%d'%j].shape
 x=c+(np.arange(w)+.5)*a
 lat=f+(np.arange(h)+.5)*e
 y=np.radians(lat[(lat>=-34.25)&(lat<-34)])
 l=edge(y,10);u=edge(y,15)
 assert x[0]<l.min() and x[-1]>u.max() and (u>l).all()
 x=x[(x>=l.min())&(x<u.max())]
 weight=np.cos(y)*R**2*np.radians(a)*np.radians(-e)
 n=0;tot=np.zeros(10)
 for i in range(0,len(y),128):
  s=slice(i,i+128);inside=(x>=l[s,None])&(x<u[s,None])
  n+=inside.sum()
  az=[]
  for k in range(4):
   m=data['mask%d'%k];p,_,z,_,v,b=data['affine%d'%k]
   col=np.floor((x-z)/p).astype(int);row=np.floor((np.degrees(y[s])-b)/v).astype(int)
   assert min(col)>=0 and min(row)>=0 and max(col)<m.shape[1] and max(row)<m.shape[0]
   az.append(m[np.ix_(row,col)])
  un=np.logical_or.reduce(az)
  out=x>=float(data['edge'])
  terms=[inside,*az,un,out,out&un,out&az[0],(~out)&un]
  tot+=np.array([np.sum(weight[s]*(inside&t).sum(1))for t in terms])
 return [j,n,tot[0],*(tot[1:]/tot[0]),tot[7],tot[0]-tot[5]]
with open('detail.csv','w')as t:
 w=csv.writer(t);w.writerow('grid pixels area gp dhj auv deep any outside outside_and_any outside_and_gp inside_and_any outside_imaged_km2 blank_km2'.split())
 for j in [0,2]:
  z=count(j);print(z[:2],np.round(z[2:],7));w.writerow(z)
