# Inputs traceable to Ashton et al Tables 2–4 and Malaysian MOT log p41.
import math as m
A=6378.137
F=1/298.257223563
E=F*(2-F)
C=.299792458 # km/us
G=(-2368.8,4881.1,-3342.0)
K=(-1293.0,6238.3,303.5)
p0=(18177.5,38051.7,440.)
p1=(18178.4,38050.8,390.5)
v0=(.00160,-.00151,-.08188)
v1=(.00150,-.00158,-.08321)
T1=569.416 # s after 00:10 UTC
T2=577.443
B=-495679.
R1=23000-4600
R2=49660-4*7820
def sat(t=T1):
 u=t/600
 return tuple((1-u)**2*((1+2*u)*a+u*600*c)+u*u*((3-2*u)*b+(u-1)*600*d)for a,b,c,d in zip(p0,p1,v0,v1))
def slant(s=None,timing=R1,bias=B,ground=G):
 return C*(timing-bias)/2-m.dist(s or sat(),ground)
def section(lat,h):
 p=m.radians(lat);n=A/m.sqrt(1-E*m.sin(p)**2)
 return (n+h)*m.cos(p),(n*(1-E)+h)*m.sin(p)
def solve(lat,h,s=None,timing=R1,bias=B,ground=G,branch=1):
 if s is None:s=sat()
 x,y,z=s
 r,w=section(lat,h)
 d=slant(s,timing,bias,ground)
 if d<=0:raise ValueError('negative range')
 rho=m.hypot(x,y)
 cosang=(r*r+rho*rho+(w-z)**2-d*d)/(2*r*rho)
 if abs(cosang)>1:raise ValueError('no intersection')
 return m.degrees(m.atan2(y,x)+branch*m.acos(cosang))
def point(lat,lon,h):
 r,z=section(lat,h);a=m.radians(lon)
 return r*m.cos(a),r*m.sin(a),z
def predicted(lat,lon,h,t=T1):
 s=sat(t)
 return B+2*(m.dist(G,s)+m.dist(point(lat,lon,h),s))/C
if __name__=='__main__':
 for t,timing in [(T1,R1),(T2,R2)]:print(t,sat(t),m.dist(G,sat(t)),slant(sat(t),timing))
 for lat in [-25,-30,-34.5,-35,-36,-40]:print(lat,[round(solve(lat,h),6)for h in [0,4,10,12]],solve(lat,10,sat(T2),R2))
