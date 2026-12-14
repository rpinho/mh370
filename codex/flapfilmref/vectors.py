import numpy as np
from pyproj import Geod
import csv
G=Geod(ellps='WGS84')
scale=np.array([G.inv(147.278,-43.0645,147.296,-43.0645)[2]/719,-G.inv(147.287,-43.060,147.287,-43.069)[2]/492])
X=np.loadtxt('manual.csv',delimiter=',',skiprows=1)[:,1:].reshape(19,10,2)
def save(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:round(float(v),7)if isinstance(v,(float,np.floating))else v for k,v in r.items()})
def mag(a):return np.linalg.norm(a,axis=-1)
def bearing(a):return np.degrees(np.arctan2(a[...,0],a[...,1]))%360
def diff(a,b):return (bearing(b)-bearing(a)+180)%360-180 # a left of b
def rotate(a,angle):
 theta=np.radians(angle)
 return a*np.cos(theta)+np.stack([-a[...,1],a[...,0]],axis=-1)*np.sin(theta)
def unit(a):return a/mag(a)[...,None]
def speed(p,method='end',s=scale):
 n=p.shape[-3];w=np.arange(n,dtype=float);w-=w.mean();w=w/(w@w)
 if method=='end':w=np.zeros(n);w[[0,-1]]=np.array([-1.,1.])/(n-1)
 return np.einsum('...tij,t->...ij',p,w)*s/150
def vel(v):
 D=np.mean(v[...,5:8,:],axis=-2);U=np.mean(v[...,2:5,:],axis=-2);F=v[...,0,:];R=v[...,1,:]
 C=v[...,8,:];S=v[...,9,:]
 return {'F':F,'R':R,'D':D,'U':U,'W':U-D,'L':F-D,'E':F-U,'Rrel':R-D,'Crel':C-D,'Srel':S-D,'SminusC':S-C}
def analysis(v):
 A=vel(v);L,W,E,H,T,M=[A[k]for k in ['L','W','E','Crel','Srel','SminusC']]
 return dict(FLspeed=mag(L),wavespeed=mag(W),difference=mag(L)-mag(W),residualspeed=mag(E),FLbearing=bearing(L),wavebearing=bearing(W),residualbearing=bearing(E),FLleft=diff(L,W),residualleft=diff(E,W),circlewind=mag(H)/.012,windbearing=bearing(H),FLleft_circle=diff(L,H),Wleft_circle=diff(W,H),residualleft_circle=diff(E,H),squareleft=diff(T,H),SminusCspeed=mag(M),SminusCleft=diff(M,H))
def main():
 stats=[];details=[]
 for a,b in [(2,9),(9,16),(2,16),(0,9),(9,18),(0,18),(1,9),(9,17),(1,17)]:
  for method in ['end','ols']:
   v=speed(X[a:b+1],method);q=analysis(v)
   stats.append(dict(a=a,b=b,method=method,**q))
   for k,r in vel(v).items():details.append(dict(a=a,b=b,method=method,object=k,east=r[0],north=r[1],speed=mag(r),direction=bearing(r)))
 save('estimates',stats);save('details',details)
 print('scale',scale)
if __name__=='__main__':main()
