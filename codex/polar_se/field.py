from dynam import *
from functools import lru_cache
import re
UTC=1169.416
pressure=[1000.,925.,850.,700.,600.,500.,400.,300.,250.,200.,150.]
L=np.log(np.array(pressure)*100).tolist()
@lru_cache(None)
def raw(prod):
    vs=[]
    for var in ['hgt','air','uwnd','vwnd']:
        s=Path(prod+'_'+var+'.txt').read_text()
        t,z,y,x=[np.fromstring(line,sep=',') for line in re.findall(r'\.(?:time|level|lat|lon)\[\d+\]\n([^\n]+)',s)]
        assert list(t)==[1877466,1877472,1877478] and list(z)==pressure
        assert np.array_equal(x,np.arange(85,102.5,2.5)) and np.array_equal(y,np.arange(15,-42.5,-2.5))
        a=np.full((3,11,23,7),np.nan)
        for i,j,k,line in re.findall(r'^\[(\d+)\]\[(\d+)\]\[(\d+)\], (.+)$',s,re.M):
            a[int(i),int(j),int(k)]=np.fromstring(line,sep=',')
        assert np.isfinite(a).all()
        vs.append(a)
    b=np.stack(vs,axis=-1)
    assert np.min(np.diff(b[...,0],axis=1))>0
    return b
def from_grid(a):
    cells={}
    def lookup(t,x,y,h,vel=None):
        # Inputs in seconds from first log-on, degrees longitude, degrees latitude, metres.
        i=(x-85.)/2.5;j=(15.-y)/2.5
        ix=int(i);iy=int(j)
        assert 0<=i<6 and 0<=j<22 and 0<=UTC+t<=21600 and h<13200
        key=ix,iy
        if key not in cells:
            c=a[1:,:,iy:iy+2,ix:ix+2].transpose(1,4,0,2,3).reshape(11,4,8).copy()
            for bit in (1,2,4):
                for k in range(8):
                    if bit&k:c[:,:,k]-=c[:,:,k-bit]
            cells[key]=c.tolist()
        c=cells[key]
        x=i-ix;y=j-iy;r=(UTC+t)/21600.
        def val(p):
            return p[0]+p[1]*x+y*(p[2]+x*p[3])+r*(p[4]+p[5]*x+y*(p[6]+x*p[7]))
        m=0;h1=val(c[0][0]);h2=val(c[1][0])
        while h>h2:
            m+=1;h1=h2;h2=val(c[m+1][0])
        lo=c[m];hi=c[m+1]
        w=max(0.,(h-h1)/(h2-h1));a1=1.-w
        P=math.exp(a1*L[m]+w*L[m+1])
        temp=a1*val(lo[1])+w*val(hi[1])
        u1,u2=val(lo[2]),val(hi[2]);v1,v2=val(lo[3]),val(hi[3])
        u=a1*u1+w*u2;v=a1*v1+w*v2
        if vel is None:return P,temp,u,v
        dx,dy,dh=vel
        def Dt(p):
            return ((p[1]+y*p[3]+r*(p[5]+y*p[7]))*dx/2.5-(p[2]+x*p[3]+r*(p[6]+x*p[7]))*dy/2.5
                    +(p[4]+p[5]*x+y*(p[6]+x*p[7]))/21600.)
        dw=(dh-a1*Dt(lo[0])-w*Dt(hi[0]))/(h2-h1) if h>h1 else 0.
        du=a1*Dt(lo[2])+w*Dt(hi[2])+dw*(u2-u1)
        dv=a1*Dt(lo[3])+w*Dt(hi[3])+dw*(v2-v1)
        return du,dv
    return lookup
@lru_cache(None)
def met(prod):
    return from_grid(raw(prod))
def geovel(x,y,h,ve,vn):
    r=1-g.es*math.sin(y*d)**2
    rn=g.a/math.sqrt(r)
    return ve/((rn+h)*math.cos(y*d)*d),vn/((rn*(1-g.es)/r+h)*d)
