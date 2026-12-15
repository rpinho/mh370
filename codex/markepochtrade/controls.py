from curves import *
import lower
from copy import deepcopy
from pyproj import Geod,Transformer
from scipy.interpolate import PchipInterpolator
from zipfile import ZipFile
geo=Geod(ellps='WGS84')
cart=Transformer.from_crs(4979,4978,always_xy=True)
rng=np.random.default_rng(430308)
A=np.radians(145.)
rotation=np.array([[np.cos(A),-np.sin(A)],[np.sin(A),np.cos(A)]])
with ZipFile('../../markradio15/src/boeing.zip') as z:
    raw=np.loadtxt(z.open('Case 04.csv'),skiprows=1,delimiter=',')
ref=np.loadtxt('../../markaltcontinue/src/trajectory.csv',skiprows=1,delimiter=',')[-1,1:3]
p=raw[:,1:3]*1852
chart=PchipInterpolator(raw[:,0],p-p[-1]-ref)
rotatedFirst=PchipInterpolator(raw[:,0],(p-p[-1]-ref)@rotation)
def xy(t,k=0):
    return chart(t,k)@rotation
def unitv(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def dotv(a,b):return np.sum(a*b,axis=-1)
def project(dr,h):
    a,b=dr.T
    x,y,_=geo.fwd(a*0+92.4070625,b*0-35.8235625,np.degrees(np.arctan2(a,b)),np.hypot(a,b))
    return np.stack(cart.transform(x,y,h),-1)
def geoState(i):
    # Independent Hermite basis in seconds relative to last ephemeris endpoint.
    s=-30.584+8.027*i
    X=np.array([18178400.,38050800.,390500.])
    V=np.array([1.5,-1.58,-83.21])
    y=np.array([18177500.,38051700.,440000.])-X+600*V
    z=np.array([1.60,-1.51,-81.88])-V
    a=(3*y+600*z)/600**2
    b=(2*y+600*z)/600**3
    if i==1:return X+s*V,V
    return X+s*(V+s*(a+s*b)),V+s*(2*a+s*3*b)
def direct(t,h,v,i,mode,step,ep=None,xy=xy):
    dr=xy(t);vel=xy(t,1)
    zero=np.zeros_like(t)
    X=project(dr,zero)
    up=unitv(X*np.array([1.,1.,1/(1-1/298.257223563)**2]))
    if mode=='chart':
        east=unitv(np.stack([-up[:,1],up[:,0],zero],-1))
        H=vel[:,0,None]*east+vel[:,1,None]*np.cross(up,east)
    else:
        height=h if mode=='altitude' else zero
        H=(project(dr+step*vel,height)-project(dr-step*vel,height))/(2*step)
    S1,V=geoState(i)
    if ep is not None:S1,V=S.F.state(-30.584+8.027*i,ep)
    ideal=42164000*np.array([np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0])
    ground=np.array([-2368800,4881100,-3342000])
    d=unitv(S1-project(dr,h))
    u=unitv(ideal-X)
    return 112+1646652500/299792458*(dotv(H+v[:,None]*up-V,d)-dotv(H,u))-3615152500/299792458*dotv(V,unitv(S1-ground)),H
def coverage(records):
    n=64
    smallest=[];diff=[];vmax=[]
    for row in records:
        l,r=Q(row['l']),Q(row['r']);L=float(r-l)
        E=float(cases[row['label']]);jmax=float(J)
        C,U=lower.cell(l,r)
        p=rng.uniform(size=n)
        p[:16]=np.tile([0,.5,1,1-1e-7],4)
        t=float(l)+L*p
        bend=sum(map(lambda x:abs(float(x)),C))*jmax*L**2/8
        rem=0.
        actual={}
        for k,c in enumerate(C):
            u=t+8.027*k
            i=int(l+k*delay)
            a=float(l+k*delay-i)
            y=u-i
            j=rng.uniform(-1,1,n)*jmax
            j[:16]=np.repeat([1,-1,1,-1],4)*jmax
            sign=rng.uniform(-1,1,n)
            sign[:16]=np.repeat([1,1,-1,-1],4)
            z=sign*(6-np.abs(j)/2)-j/2
            h0,h1=rng.uniform(-E,E,(2,n))
            h0[:16]=-np.sign(sign[:16])*E
            h1[:16]=np.sign(sign[:16])*E
            h0+=float(H[i]);h1+=float(H[i+1])
            h=h0+(h1-h0)*y+z*(y*y-y)/2+j*(y**3-y)/6
            def speed(x):return h1-h0+z*(x-.5)+j*(3*x*x-1)/6
            rem+=float(c)*((1-p)*speed(a)+p*speed(a+L))
            for mode,b in U.items():
                F,V=direct(u,h,speed(y),k,mode,.1)
                f,v=direct(u,h,speed(y),k,mode,.02)
                diff.append(abs(F-f).max());vmax.append(np.linalg.norm(V-v,axis=-1).max())
                actual[mode]=actual.get(mode,0)+F*(1-2*k)
        for mode,b in U.items():
            envelope=float(b[0])*(1-p)+float(b[1])*p+rem+bend
            smallest.append(np.min(envelope-actual[mode]))
    assert min(smallest)>0 and max(diff)<1.e-6 and max(vmax)<1.e-5
    print(len(records)*n,'cubic pairs ×3 modes, minimum upper slack',format(min(smallest),'.7g'),
          'Hz, two differentiation scales maximum differences',format(max(diff),'.5g'),'Hz',format(max(vmax),'.5g'),'m/s')
def regress():
    diffs=[]
    for k in cases:
        lower0,upper0=(9.30158,9.3037198) if k=='exact' else (7.152655,7.1550242)
        fixed=mesh(32,cases[k])(303.5)[0]
        assert lower0<=fixed<=upper0
        fits=json.loads(Path('fits.json').read_text())[k]
        t=Q(fits['chart']['t'])
        rows=[list(map(Q,r)) for r in list(csv.reader(open(k+'.csv')))[1:]]
        hv=[state(rows,t+i*delay) for i in [0,1]]
        bounds=intervals(t,hv)
        for mode,fit in fits.items():
            err=[]
            for i,(h,v) in enumerate(hv):
                for j,ep in enumerate(['hermite','linear']):
                    y,x=direct(np.array([float(t+i*delay)]),np.array([float(h)]),np.array([float(v)]),i,mode,.1,ep)
                    assert bounds[mode][i][j].contains(float(y[0]))
                    if mode=='chart':
                        alt,_=direct(np.array([float(t+i*delay)]),np.array([float(h)]),np.array([float(v)]),i,mode,.1,ep,rotatedFirst)
                        diffs.append(abs(y[0]-alt[0]))
                    err.append([182,-2][i]-y[0]-float(Q(fit['shift']))-(1-i)*float(Q(fit['extra'])))
            assert min(err)>-28 and max(err)<18
            print(k,mode,'minimum direct residual slack',format(min(min(err)+28,18-max(err)),'.7g'))
    assert min(diffs)>.0004 and max(diffs)>.0025
    print('negative control, moving rotation before componentwise PCHIP gives maximum discrepancy Hz',format(max(diffs),'.7g'))
def inject():
    n=4096
    common=rng.uniform(17,130,n)
    correction=rng.uniform(0,12,n)
    errs=rng.uniform(-28,18,(2,n))
    a=182-common-correction-errs[0];b=-2-common-errs[1]
    def passfull(x,y):
        return np.maximum(17,np.maximum(164-x-correction,-20-y))<=np.minimum(130,np.minimum(210-x-correction,26-y))
    assert np.all(passfull(a,b)) and not np.any(passfull(b,a))
    assert np.all(138-(a-b)<=correction)
    scrambled=passfull(a,rng.permutation(b))
    print(n,'shift and correction injections, all reversals failed,',int(scrambled.sum()),'scrambles passed')
    for j in range(2):
        t=rng.uniform(301.5,305.5,n)+8.027*j
        h=rng.uniform(9800,11000,n)
        z=rng.uniform(-100,-30,n)
        f,v=direct(t,h,z,j,'altitude',.1)
        g,w=direct(t,h,z,j,'altitude',.05)
        assert abs(f-g).max()<1.e-6 and np.max(np.linalg.norm(v-w,axis=-1))<1.e-5
        bad=np.roll(w,1,axis=0)
        assert np.min(np.linalg.norm(v-bad,axis=-1))>1.e-5
    print(2*n,'projected velocities reproduced, cyclic reassignments rejected')
inject()
records=json.loads(Path('cert.json').read_text())
coverage(records)
regress()
for k in range(3):
    rows=deepcopy(records)
    if k==0:rows.pop(0)
    if k==1:rows[0]['ends'][0]['L']['301']='1/13'
    if k==2:rows[0]['r']=str(Q(rows[0]['l'])+Q(1,32))
    try:lower.verify(rows)
    except AssertionError:pass
    else:raise AssertionError('altered certificate passed')
print('three corrupt certificates rejected')
