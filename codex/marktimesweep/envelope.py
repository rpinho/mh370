import sys
sys.path.insert(0,'../../markkinbound/src')
from radio import *
from functools import lru_cache
def arb(q):
    return R(q.numerator)/q.denominator
delay=Q('8.027')
H0,end=inp()
def drate(i,y):
    az=R.pi()*145/180
    x,z=[pchip([a[k] for a in H0],i,y)[1] for k in (1,2)]
    return [x*az.cos()+z*az.sin(),z*az.cos()-x*az.sin()]
@lru_cache(None)
def slot(start,stop):
    C=[];base=[Q(0),Q(0)]
    for j,ep in enumerate(['hermite','linear']):
        i=int(start+delay*j);l=start+delay*j-i;r=stop+delay*j-i
        assert 0<=l<r<=1
        y=arb((l+r)/2)+radius(arb((r-l)/2))
        X,up,_,_,_=projection(H0,end,i,y)
        east=unit([-X[1],X[0],R(0)])
        north=cross(up,east)
        a,b=[R(row[-1])*R('0.3048') for row in H0[i:i+2]]
        assert b-a+R('.3048')+3<0
        h=a+(b-a)*y+radius(R('.1524')+R('.75'))
        # K coefficients contain all position and height variation over the slot.
        S,_=satellite(R('-30.584')+j*R('8.027'),ep)
        u=unit(sub(S,add(X,mul(h,up))))
        az=R('64.5')*R.pi()/180
        ideal=mul(42164000,[az.cos(),az.sin(),R(0)])
        r0=unit(sub(ideal,X))
        sign=1-2*j
        K=[sign*R(1646652500)/299792458*dot(sub(u,r0),a) for a in [east,north]]
        z,c=radio(X,up,[R(0)]*3,h,j,ep)
        C.append(round_down(sign*c))
        # Quadratic velocity is endpoint interpolation plus 4p(1-p) times its midpoint defect.
        v1,v2,vm=[drate(i,arb(q)) for q in (l,r,(l+r)/2)]
        bend=dot(K,sub(vm,mul(R('.5'),add(v1,v2))))
        for k,v in enumerate([v1,v2]):
            base[k]+=round_up(sign*z+dot(K,v))+max(Q(0),round_up(bend))
    return C,base
if __name__=='__main__':
    for m in [8,16,32,64,128,256]:
        t=Q('303.09375');C,b=slot(t,t+Q(1,m))
        print(m,list(map(float,C)),list(map(float,b)))
