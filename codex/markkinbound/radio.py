from flint import arb as R,ctx
from fractions import Fraction as Q
from pathlib import Path
from zipfile import ZipFile
import csv, json
from io import TextIOWrapper
ctx.prec=140
def add(x,y):return [a+b for a,b in zip(x,y)]
def sub(x,y):return [a-b for a,b in zip(x,y)]
def mul(k,x):return [k*a for a in x]
def dot(x,y):return sum(a*b for a,b in zip(x,y))
def norm(x):return dot(x,x).sqrt()
def unit(x):return mul(1/norm(x),x)
def cross(x,y):return [x[i-2]*y[i-1]-x[i-1]*y[i-2] for i in range(3)]
def radius(x):return R(0,x.upper())
def round_up(x):
    q=Q(str(round(float(x.upper()),9)))+Q(1,10**8)
    assert R(q.numerator)/q.denominator>x
    return q
def round_down(x):return -round_up(-x)
def inp():
    with ZipFile('../../markradio15/src/boeing.zip') as z:
        rows=list(csv.reader(TextIOWrapper(z.open('Case 04.csv'))))[1:]
    assert [int(row[0]) for row in rows]==list(range(454))
    end=Path('../../markaltcontinue/src/trajectory.csv').read_text().strip().splitlines()[-1].split(',')[1:3]
    return rows,list(map(R,end))
def pchip(col,i,y):
    x=[R(a)*1852 for a in col[i-1:i+3]]
    a,b,c=[u-v for u,v in zip(x[1:],x[:-1])]
    assert a*b>0 and b*c>0
    p,q=2*a*b/(a+b),2*b*c/(b+c)
    u=3*b-2*p-q;v=p+q-2*b
    return x[1]+y*(p+y*(u+y*v)),p+y*(2*u+3*y*v)
def projection(rows,end,i,y):
    lon=R('92.4070625')*R.pi()/180;lat=R('-35.8235625')*R.pi()/180
    az=R.pi()*145/180
    def turn(x,y):
        return [x*az.cos()+y*az.sin(),y*az.cos()-x*az.sin()]
    cols=[[a[k] for a in rows] for k in (1,2)]
    pv=[pchip(col,i,y) for col in cols]
    motion=turn(*[a[1] for a in pv])
    dr=turn(*[v[0]-R(c[-1])*1852-d for c,v,d in zip(cols,pv,end)])
    up=[lon.cos()*lat.cos(),lon.sin()*lat.cos(),lat.sin()]
    east=[-lon.sin(),lon.cos(),R(0)]
    north=cross(up,east)
    U=unit(add(mul(dr[0],east),mul(dr[1],north)))
    a=6378137
    f=1/R('298.257223563')
    D=[R(1),R(1),1/(1-f)**2]
    N=a/(1-f*(2-f)*lat.sin()**2).sqrt()
    X=[N*v/d for v,d in zip(up,D)]
    def diag(x):return [v*d for v,d in zip(x,D)]
    assert norm(dr)<100000 and D[2]<R('1.01') and (1-f)*a>6350000
    n=768
    ds=norm(dr)/n
    j=R('2e-13')
    eps=[radius(ds**3*j/6)]*3;eta=[radius(ds**2*j/2)]*3
    for _ in range(n):
        w=diag(X)
        acc=mul(-dot(U,diag(U))/dot(w,w),w)
        X=add(add(X,mul(ds,U)),add(mul(ds**2/2,acc),eps))
        U=add(add(U,mul(ds,acc)),eta)
    up=unit(diag(X))
    east=unit([-X[1],X[0],R(0)])
    north=cross(up,east)
    return X,up,add(mul(motion[0],east),mul(motion[1],north)),dr,motion
def satellite(t,kind):
    p=list(map(R,['18178400','38050800','390500']))
    v=list(map(R,['1.5','-1.58','-83.21']))
    if kind=='linear':return add(p,mul(t,v)),v
    # Cubic Hermite interpolation from -600 to 0 s with velocities in SI.
    P=list(map(R,['18177500','38051700','440000']))
    V=list(map(R,['1.6','-1.51','-81.88']))
    z=1+t/600
    x=add(add(mul((1+2*z)*(1-z)**2,P),mul(600*z*(1-z)**2,V)),
          add(mul(z*z*(3-2*z),p),mul(600*z*z*(z-1),v)))
    u=add(mul(6*z*(1-z)/600,sub(p,P)),add(mul((1-z)*(1-3*z),V),mul(z*(3*z-2),v)))
    return x,u
def radio(X,up,hor,h,i,ep):
    S,V=satellite(R('-30.584')+i*R('8.027'),ep)
    u=unit(sub(S,add(X,mul(h,up))))
    a=R('64.5')*R.pi()/180
    ideal=mul(42164000,[a.cos(),a.sin(),R(0)])
    ground=[R(-2368800),R(4881100),R(-3342000)]
    c=R(299792458)
    base=112+R(1646652500)/c*(dot(u,sub(hor,V))-dot(unit(sub(ideal,X)),hor))-R(3615152500)/c*dot(V,unit(sub(S,ground)))
    slope=R(1646652500)/c*dot(u,up)
    return base,slope
def coefficients():
    rows,end=inp()
    out=[]
    for k,(i,frac) in enumerate([(303,'0.5'),(311,'0.527')]):
        y=R(frac)
        X,u,hor,dr,motion=projection(rows,end,i,y)
        print('geometry',i,'dr',dr,'motion',motion,'ECEF radii',[float(a.rad()) for a in X])
        a,b=[R(row[-1])*R('0.3048') for row in rows[i:i+2]]
        for cap in [6,8,60]:
            E=R('0.1524')
            h=a+(b-a)*y+radius(E+cap*y*(1-y)/2)
            v=b-a+radius(2*E+cap*(y*y+(1-y)**2)/2)
            assert v<0
            for ep in ['linear','hermite']:
                b0,c=radio(X,u,hor,h,k,ep)
                info=dict(epoch=i,cap=cap,ep=ep)
                for name,z in [('b',b0),('c',c),('h',h),('v',v)]:
                    info[name+'L']=str(round_down(z));info[name+'U']=str(round_up(z))
                out.append(info)
                if cap==6:print(ep,'B',b0,'coef',c,'h',h,'v',v)
    Path('radio.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':coefficients()
