"""Bound the maximum clearance on candidate boxes against native rectangles."""
import csv,json
from contextlib import ExitStack
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import rasterio as rio
from scan import Q
import grid
from paths import paths

# A 0.018 degree halo gives >1,500 m clearance to every omitted pixel.
# The cap also keeps any relevant geodesic strictly in the halo.
HALO=.018
CAP=1400.
PAD=.0002

def scale(phi):
    a=6378137.;f=1/298.257223563;e2=f*(2-f)
    t=np.deg2rad(phi)
    k=1-e2*np.sin(t)**2
    return np.pi/180*np.array([a*np.cos(t)/np.sqrt(k),a*(1-e2)/k**1.5])

def bounds(ymin,ymax):
    a,b=scale(ymin-HALO),scale(ymax+HALO)
    return np.minimum(a,b)-.01,np.maximum(a,b)+.01

def pixels(ds,lo,hi,other,edge=True):
    centers=[];half=[]
    for k,src in enumerate(ds):
        m=src.transform
        l=max(int(np.floor((lo[0]-m.c)/m.a)),0)
        r=min(int(np.ceil((hi[0]-m.c)/m.a)),src.width)
        u=max(int(np.floor((hi[1]-m.f)/m.e)),0)
        d=min(int(np.ceil((lo[1]-m.f)/m.e)),src.height)
        if r<=l or d<=u:continue
        z=src.read(1,window=((u,d),(l,r)))
        active=(z!=256) if k==1 and other else (z>0)&(z!=256)
        if edge:
            # Query points lie strictly in all-layer blank cells. The nearest
            # point of a filled pixel union is on its exposed boundary.
            active&=~ndi.binary_erosion(active,structure=np.ones((3,3)))
        y,x=np.nonzero(active)
        if not len(x):continue
        centers.append(np.c_[m.c+(l+.5+x)*m.a,m.f+(u+.5+y)*m.e])
        half.append(np.broadcast_to([m.a/2,-m.e/2],(len(x),2)))
    if not centers:return np.empty((0,2)),np.empty((0,2))
    return np.vstack(centers),np.vstack(half)

class Distances:
    def __init__(self,centers,half,origin,low,high):
        self.origin=origin
        self.centers=(centers-origin)*low
        self.half=half*low
        self.tree=cKDTree(self.centers)
        self.diag=np.max(np.linalg.norm(self.half,axis=1))+PAD
        self.low=low
        self.factor=np.max(high/low)
    def __call__(self,ll):
        q=(ll-self.origin)*self.low
        d=self.tree.query(q)[0]
        # Any rectangle whose center lies beyond d + maxHalfDiagonal
        # loses to the pixel attaining center distance d.
        hit=self.tree.query_ball_point(q,d+self.diag)
        size=np.array([len(a) for a in hit])
        ix=np.concatenate(hit)
        v=abs(np.repeat(q,size,axis=0)-self.centers[ix])-self.half[ix]
        return np.minimum.reduceat(np.linalg.norm(np.maximum(v,0),axis=1),np.r_[0,np.cumsum(size)[:-1]])

def refine(ds,strokes,other):
    t=grid.transform
    j=np.repeat(strokes[:,1],strokes[:,3]-strokes[:,2])
    i=np.concatenate([np.arange(a,b) for a,b in strokes[:,2:]])
    p=np.c_[t.c+(i+.5)*t.a*Q,t.f+(j+.5)*t.e*Q]
    h=np.array([t.a,-t.e])*Q/2.
    lo=p.min(0)-h;hi=p.max(0)+h
    assert 84.98<lo[0]-HALO and -40.215<lo[1]-HALO
    assert 96.42>hi[0]+HALO and -32.61>hi[1]+HALO
    low,high=bounds(lo[1],hi[1])
    centers,half=pixels(ds,lo-HALO,hi+HALO,other)
    distances=Distances(centers,half,lo,low,high)
    best=-1.;total=0
    signs=np.array([[-1,-1],[-1,1],[1,-1],[1,1]])
    for iteration in range(20):
        d=distances(p)
        total+=len(p)
        j=np.argmax(d)
        if d[j]>best:
            best=d[j];witness=p[j]
        lower=min(CAP,best-PAD)
        # Distance to a fixed closed set is one-Lipschitz. Bound EVERY
        # point of each current box, using the upper metric envelope.
        upper=d*distances.factor+np.linalg.norm(high*h)+PAD
        ceiling=max(float(upper.max()),best*distances.factor+PAD)
        if lower>=120 and ceiling-lower<1.5:break
        if ceiling<120 and ceiling-lower<1.5:break
        if lower>=CAP or (iteration>=10 and (lower>120 or ceiling<120)):break
        assert iteration<19
        keep=upper>=best-PAD
        h=h*.5
        p=(p[keep,None,:]+h*signs).reshape(-1,2)
    assert ceiling<CAP and (lower>120 or ceiling<120)
    # Independently challenge each witness with ALL native pixels in a
    # square around it, no erosion, no spatial tree.
    c,r=pixels(ds,witness-HALO,witness+HALO,other,False)
    brute=np.linalg.norm(np.maximum(abs(c-witness)-r,0)*low,axis=1).min()
    assert abs(brute-best)<PAD
    return ['yes' if lower>120 else 'no','%.3f'%(np.floor(lower*1000)/1000),'%.3f'%(np.ceil(ceiling*1000)/1000),
            '%.11f'%witness[1],'%.11f'%witness[0],total]

def coarse(ds,row,other):
    ll=np.array([float(row['test_lon']),float(row['test_lat'])])
    delta=.003
    c,r=pixels(ds,ll-delta,ll+delta,other,False)
    low,high=bounds(ll[1],ll[1])
    distance=min(240.,float(np.linalg.norm(np.maximum(abs(c-ll)-r,0)*low,axis=1).min(initial=250.))-PAD)
    assert distance>=120,(distance,row)
    return ['yes','%.3f'%(np.floor(distance*1000)/1000),'',row['test_lat'],row['test_lon'],1]
def run(ds,name,category):
    key=name+'_'+category
    p=np.load(key+'.npz')['possible']
    with open(key+'.csv') as f:rows=list(csv.DictReader(f))
    with open(key+'_refined.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['component','outer','has_disk','lower_m','upper_m','test_lat','test_lon','boxes_checked','inside_gp'])
        total=0
        for row in rows:
            k=int(row['component'])
            if int(row['witness_cells']) and (int(row['candidate_cells'])>15000 or max(int(row[t+'1'])-int(row[t+'0']) for t in ('row','col'))>400):
                r=coarse(ds,row,name=='dhj0valid')
            else:
                r=refine(ds,p[p[:,0]==k],name=='dhj0valid')
            total+=int(r[0]=='yes')
            b=ds[0].bounds
            inside=b.left<=float(r[4])<=b.right and b.bottom<=float(r[3])<=b.top
            w.writerow([k,row['outer_component'],*r,int(inside)])
            f.flush()
        print(key,total,'of',len(rows),'admit a disk',flush=True)
if __name__=='__main__':
    import sys
    with ExitStack() as stack:
        ds=[stack.enter_context(rio.open(p)) for p in paths]
        for name in (sys.argv[1:] or ['primary','dhj0valid']):
            for category in ['enclosed','unresolved']:run(ds,name,category)
