from math import radians,sin,cos,sqrt,atan2,pi,hypot
from pyproj import Geod
EARTH=6371.0088
G=Geod(ellps='WGS84')
def check(a):
    x,y=a
    if not (-180<=x<=180 and -90<=y<=90):raise ValueError('invalid lon,lat')
    return a

def hav(a,b):
    x,y=map(radians,check(a));u,v=map(radians,check(b))
    r=sin(.5*(y-v))**2+cos(v)*cos(y)*sin(.5*(x-u))**2
    return 2*EARTH*atan2(sqrt(r),sqrt(max(0,1-r)))
def vec(a):
    x,y=map(radians,check(a))
    return cos(y)*cos(x),cos(y)*sin(x),sin(y)
def cross(a,b):
    x,y,z=vec(a);u,v,w=vec(b)
    return EARTH*atan2(hypot(y*w-z*v,z*u-x*w,x*v-y*u),x*u+y*v+z*w)
def dist(a,b):
    return G.inv(*check(a),*check(b))[2]/1000
def xy(a,b):
    z,_,d=G.inv(*check(a),*check(b));return d*sin(radians(z))/1000,d*cos(radians(z))/1000
def ray(q,points):
    x,y=q
    return sum((b>y)!=(d>y) and (a+(c-a)*(y-b)/(d-b)>x)
      for (a,b),(c,d) in zip(points,points[1:]+points[:1]))%2==1
def wind(q,points):
    s=0
    for (x,y),(u,v) in zip(points,points[1:]+points[:1]):
        x-=q[0];u-=q[0];y-=q[1];v-=q[1]
        s+=atan2(x*v-y*u,x*u+y*v)
    return abs(s)>pi
def between(q,a,b):
    x,y=xy(q,a);u,v=xy(q,b)
    d=(x-u)**2+(y-v)**2
    t=max(0,min(1,(x*(x-u)+y*(y-v))/d)) if d else 0.
    return hypot(x+t*(u-x),y+t*(v-y)),t
def minseg(q,a,b):
    # Ternary search of exact ellipsoidal segment length, with endpoints.
    z,_,d=G.inv(*a,*b)
    def f(t):return dist(q,G.fwd(*a,z,t*d)[:2])
    l,r=0.,1.
    for _ in range(50):
        x,y=(2*l+r)/3,(l+2*r)/3
        if f(x)<f(y):r=y
        else:l=x
    return min((f(t),t)for t in (0.,.5*(l+r),1.))
def tests():
    from random import Random
    rnd=Random(314159)
    worst=rel=0
    for i in range(10000):
        x,y=rnd.uniform(-180,180),rnd.uniform(-80,80)
        a=(x,y);b=(rnd.uniform(-180,180),rnd.uniform(-80,80))
        worst=max(worst,abs(hav(a,b)-cross(a,b)))
        rel=max(rel,abs(hav(a,b)/dist(a,b)-1))
        for expect,km in [(True,rnd.uniform(0,9)),(False,rnd.uniform(11,2100))]:
            c=G.fwd(*a,rnd.uniform(-180,180),km*1000)[:2]
            for fn in hav,cross,dist: assert (fn(a,c)<10)==expect
        if i<1000:
            mismatch=(x,y+(-1 if y>0 else 1)*rnd.uniform(1,5))
            assert all(fn(a,mismatch)>100 for fn in (cross,hav,dist))
    assert worst<1e-6 and rel<.006
    for i in range(5000):
        cx,cy=rnd.uniform(90,100),rnd.uniform(-40,-30)
        angle=rnd.uniform(0,pi)
        points=[(cx+.1*cos(angle+2*pi*k/7),cy+.1*sin(angle+2*pi*k/7)) for k in range(7)]
        if i%2:points.reverse()
        for expected,r in [(False,.11),(True,.08)]:
            w=rnd.uniform(0,2*pi);q=(cx+r*cos(w),cy+r*sin(w))
            assert wind(q,points)==ray(q,points)==expected
        if i<1000:
            a=G.fwd(cx,cy,angle*180/pi,30000)[:2]
            b=G.fwd(cx,cy,angle*180/pi+180,30000)[:2]
            assert between((cx,cy),a,b)[0]<1e-7 and minseg((cx,cy),a,b)[0]<1e-5
    try:dist((90,45),(-35,93))
    except ValueError:pass
    else:raise AssertionError('coordinate swap not detected')
    assert dist((93,-35),(93,35))>7000
    assert max(between((93,-35),(93,-35),(93,-35)))<1e-9
    return dict(rand_pairs=10000,near=10000,far=10000,scrambled=1000,inside=5000,outside=5000,
        bisected=1000,angle_disagreement_km=round(worst,9),max_diff_sph_wgs84=round(rel,6))
if __name__=='__main__':print(tests())
