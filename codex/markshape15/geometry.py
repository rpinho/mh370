import cv2 as cv
import numpy as np
from pyproj import Geod
import csv
cv.setNumThreads(1)
geo=Geod(ellps='WGS84')

def unit(az):
    t=np.deg2rad(az)
    return np.array([np.sin(t),np.cos(t)])
def rot(az):
    c,s=np.cos(np.deg2rad(az)),np.sin(np.deg2rad(az))
    return np.array([[c,-s],[s,c]])
def bearing(v):return float(np.rad2deg(np.arctan2(*v))%180)
def delta(a,b):return abs((a-b+90)%180-90)
def resultant(angles):return abs(np.mean(np.exp(2j*np.deg2rad(angles))))
def csvout(name,labels,rows):
    with open(name+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(labels.split())
        for row in rows:w.writerow([round(float(q),5) if isinstance(q,(np.floating,float)) else q for q in row])
class Hole:
    def __init__(self,mask,res=5,conn=4):
        ctr=np.array(mask.shape[::-1])//2
        self.step=res
        self.masked=bool(mask[tuple(ctr[::-1])])
        if not self.masked:return
        n,lab,stats,_=cv.connectedComponentsWithStats(mask.astype('uint8'),connectivity=conn)
        i=lab[tuple(ctr[::-1])]
        x,y,w,h,n=stats[i]
        self.clipped=x==0 or y==0 or x+w==mask.shape[1] or y+h==mask.shape[0]
        shape=(lab[y:y+h,x:x+w]==i).astype('uint8')
        self.mask=np.pad(shape,1)
        pix=np.column_stack(np.nonzero(shape)[::-1])
        xy=(pix+[x,y]-ctr)*res
        self.c=xy.mean(0)
        self.origin=pix.mean(0)+1
        self.p=xy-self.c
        self.area=n*res**2
        C=self.p.T@self.p/n
        eig,vec=np.linalg.eigh(C)
        self.az=bearing(vec[:,1])
        self.aspect=np.sqrt(eig[1]/max(eig[0],1e-8))
        self.spans=(np.ptp(self.p@vec,axis=0)+res)[::-1]
    def intersect(self,other,matrix):
        # Sample the other's occupancy at transformed centers of this component.
        q=np.rint((self.p@matrix.T)/other.step+other.origin).astype(np.int32)
        return other.mask[q[:,1].clip(0,other.mask.shape[0]-1),q[:,0].clip(0,other.mask.shape[1]-1)].sum()*float(self.step**2)
def dice(a,b,M):
    return (a.intersect(b,M)+b.intersect(a,M.T))/(a.area+b.area)
def mirror(u):return np.eye(2)-2*np.outer(u,u)
def sections(a,b,v):
    d=np.linalg.norm(v)
    cross=v/d
    along=np.array([-cross[1],cross[0]])
    x=a.p@cross
    y=b.p@cross+d
    simple=y.min()-x.max()-a.step
    def edge(p,z):
        bins=np.rint(p@along/a.step).astype(int)
        j,k=np.unique(bins,return_inverse=True)
        zmax=np.full(len(j),-np.inf)
        np.maximum.at(zmax,k,z)
        return j,zmax
    ax,left=edge(a.p,x)
    bx,right=edge(b.p,-y)
    ix,ia,ib=np.intersect1d(ax,bx,return_indices=True)
    return simple,ix*a.step,-right[ib]-left[ia]-a.step
def texture(image,valid,res):
    # Normalize local masked amplitudes at two scales, integrate gradients only inside data.
    m=valid.astype('f')
    a=image.astype('f')
    def filt(x,r):return cv.GaussianBlur(x,(0,0),r)
    def mean(r):return filt(a*m,r)/np.maximum(filt(m,r),1.e-4)
    q=mean(1.4)-mean(12.)
    ok=(cv.erode(m,np.ones((13,13),np.uint8))>.9)&(filt(m,12.)>.8)
    if ok.sum()<1000:return np.nan,0
    dy,dx=np.gradient(q)
    g=np.column_stack([dx[ok],dy[ok]])
    g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),np.percentile(np.linalg.norm(g,axis=1),80)+1e-5)
    e,b=np.linalg.eigh(g.T@g)
    return bearing(b[:,0]),float((e[1]-e[0])/max(1e-5,e.sum()))
