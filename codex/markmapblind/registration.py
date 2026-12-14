import numpy as np
from pyproj import Transformer
from panels import crosses,marks,names
def project(ll,zone,flat=False):
    if flat:return ll
    return np.stack(Transformer.from_crs(4326,32700+zone,always_xy=True).transform(*ll.T),axis=1)/1000
def xy(a,p):return p@a[:2]+a[2]
def back(a,q):return (q-a[2])@np.linalg.inv(a[:2])
def fit(p,q):return np.linalg.lstsq(np.c_[p,np.ones(len(p))],q,rcond=None)[0]
def rms(z):return np.sqrt((z*z).sum()/len(z))
# For a handful of panels only one corner remains on a graticule row.
# Use the unrotated axes of the map projection in all fits to avoid extrapolation.
def scaled_fit(p,q):
    t=p-p.mean(0)
    a=np.diag((t*(q-q.mean(0))).sum(0)/(t*t).sum(0))
    return np.vstack([a,q.mean(0)-p.mean(0)@a])
def iso(p,q):
    t=p-p.mean(0)
    a=np.diag([1,-1])
    a=a*(((t@a)*(q-q.mean(0))).sum()/(t*t).sum())
    return np.vstack([a,q.mean(0)-p.mean(0)@a])
def cv(p,q,solver=scaled_fit):
    return np.array([xy(solver(np.delete(p,i,axis=0),np.delete(q,i,axis=0)),p[i])-q[i] for i in range(len(p))])
def zone(k):return 46 if k<6 else 47
def geofit(k):
    c=crosses[k]
    p=project(c[:,:2],zone(k));q=c[:,2:]
    solver=iso if k in (2,8) else scaled_fit
    a=solver(p,q)
    held=rms(cv(p,q,solver))
    flat=c[:,:2]*[94, 111]
    flat_error=rms(cv(flat,q,solver))
    # Size of an independent checkpoint error in pixel space.
    # Two extra pixels of latitude sensitivity for panels lacking labels.
    extra=2 if k in (2,7) else 0
    sig=np.hypot(np.hypot(1,held/np.sqrt(2)),extra)
    return a,sig,dict(held_px=held,flat_px=flat_error,sigma_px=sig,
                      e_km=sig/abs(a[0,0]),n_km=sig/abs(a[1,1]),
                      free_affine_km=rms(back(fit(p,q),q)-back(a,q)))
def geocheck():
    checks={}
    fits=[geofit(i)[0] for i in range(9)]
    # Same drawing versions 2/5 and 7/8/10/18. Check mutual positions.
    for i,j in [(0,1),(2,3),(3,4),(4,5),(1,5)]:
        d=back(fits[i],marks[i])-back(fits[j],marks[j])
        checks[names[i]+'_'+names[j]]=[rms(d),rms(d[:2]),rms(d[2:])]
    def edge(k,ends,lat_offset=0):
        en=back(fits[k],np.array(ends))*1000
        ll=np.stack(Transformer.from_crs(32700+zone(k),4326,always_xy=True).transform(*en.T),axis=1)
        return project(ll+[0,lat_offset],47)
    checks['S1-2_seam_km']=np.linalg.norm(edge(5,marks[5][:2])-edge(6,[(43,261),(300,415)]),axis=1).tolist()
    for shift in [-1,0,1]:
        seam=edge(7,[(390,41),(479,105)],shift)-edge(8,[(85,394),(188,466)])
        checks['S3-4_seam_km_lat_shift_%d'%shift]=np.linalg.norm(seam,axis=1).tolist()
        q=edge(7,[(54,489),(138,559)],shift)
        x,y=edge(6,[(312,32),(568,187)])
        v=(y-x)/np.linalg.norm(y-x)
        checks['S2-3_normal_km_lat_shift_%d'%shift]=np.abs((q-x)@[v[1],-v[0]]).tolist()
    return checks
if __name__=='__main__':
 for i in range(9):print(names[i],{k:round(v,3) for k,v in geofit(i)[2].items()})
 print(geocheck())
