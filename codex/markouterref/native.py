from grid import *
from regions import write
from contextlib import ExitStack
from scipy.spatial import cKDTree
import csv
from pyproj import Geod
G=Geod(ellps='WGS84')
def scale(y):
    t=np.deg2rad(y)
    f=1/298.257223563
    e2=f*(2-f)
    v=1-e2*np.sin(t)**2
    return np.array([np.cos(t)/v**.5,(1-e2)/v**1.5])*6378137*np.pi/180
def tests(ds,pt,alt,bound=.012):
    x,y=pt
    arrays=[]
    low=np.minimum(scale(y-.02),scale(y+.02))-.1
    high=np.maximum(scale(y-.02),scale(y+.02))+.1
    for i,d in enumerate(ds):
        m=d.transform
        l=max(0,int(np.floor((x-bound-m.c)/m.a)))
        r=min(d.width,int(np.ceil((x+bound-m.c)/m.a)))
        u=max(0,int(np.floor((y+bound-m.f)/m.e)))
        v=min(d.height,int(np.ceil((y-bound-m.f)/m.e)))
        if l>=r or u>=v:continue
        z=d.read(1,window=((u,v),(l,r)))
        ok=(z!=256)&((z!=0)|(alt and i==1))
        j,k=np.nonzero(ok)
        if len(j):
            centers=np.column_stack((m.c+(l+k+.5)*m.a,m.f+(u+j+.5)*m.e))
            arrays.append(np.column_stack(((centers-pt)*low,np.broadcast_to([m.a*.5,-m.e*.5],centers.shape)*low,np.full(len(j),i))))
    if not arrays:return lambda p:(650.,-1),lambda : (650.,0.,0.)
    allpx=np.concatenate(arrays,axis=0)
    def exact(p):
        assert np.linalg.norm(p)<240
        dd=np.linalg.norm(np.maximum(0,abs(allpx[:,:2]-p)-allpx[:,2:4]),axis=1)
        q=np.argmin(dd)
        return min(650.,float(dd[q])-.001),int(allpx[q,4])
    def improve():
        # Maximum distance from all nearby native centers on a fine local lattice.
        tree=cKDTree(allpx[:,:2])
        best=exact(np.zeros(2))[0]
        p=np.zeros(2)
        for step,span in [(8,128),(1,12),(.1,1.5)]:
            a,b=np.mgrid[-span:span+step/2:step,-span:span+step/2:step]
            q=np.column_stack((a.ravel(),b.ravel()))+p
            near,idx=tree.query(q,k=min(len(allpx),16))
            est=np.linalg.norm(np.maximum(0,abs(allpx[idx,:2]-q[:,None,:])-allpx[idx,2:4]),axis=2).min(1)
            pick=q[est.argmax()]
            val=exact(pick)[0]
            if val>best:p=pick;best=val
        return best,*(pt+p/low)
    return exact,improve
def main(mode):
    output=[]
    with rio.Env(GDAL_CACHEMAX=50000000),ExitStack() as stack:
        ds=[stack.enter_context(rio.open(p)) for p in paths]
        for r in csv.DictReader(open(mode+'_test.csv')):
            pt=np.array([float(r['lon']),float(r['lat'])])
            exact,improve=tests(ds,pt,mode=='alt')
            d,which=exact(np.zeros(2))
            if d<=120:
                clearance,x,y=improve()
            else:clearance,x,y=d,*pt
            if int(r['depth'])>=3:assert d>120
            # Independent check centered on refined point, with the radius capped below uncropped cells.
            v,_=tests(ds,np.array([x,y]),mode=='alt')
            final=min(clearance,v(np.zeros(2))[0])
            l,b,u,t=ds[0].bounds
            outside=np.hypot(max(l-x,0,x-u)*83000,max(b-y,0,y-t)*109000)>120.1
            output.append(dict(**r,initial_m=round(d,4),native_nearest_layer=which,lon2=round(x,10),lat2=round(y,10),
               lower_m=np.floor(final*100)/100,disk=int(final>120.01 and outside),certified=int(final>120.01 and outside and int(r['enclosed']))))
    write(mode+'_witness',output)
if __name__=='__main__':main('base');main('alt')
