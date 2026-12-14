"""Audit how much of each GP component still looks empty on other products."""
import csv,rasterio as rio
import numpy as np
from scipy import ndimage as ndi
from dyads import scales
from contextlib import ExitStack
paths=['../../surveygap/raw/gp.tif','../../turncomplete/raw/dhj_full.tif',
       '../../markrepeat/raw/phase0.tif','../../markrepeat/raw/phase1.tif']
def table(f):return list(csv.DictReader(open(f+'.csv')))
cc={i['id']:i for i in table('components') if i['source']=='gp4'}
with ExitStack() as stack:
    out=csv.writer(stack.enter_context(open('overlay.csv','w')),lineterminator='\n')
    out.writerow('pair tag id lat lon pixels gp_radius_lower gp_radius_upper dhj_pct phase0_pct phase1_pct any_pct dhj_emptyZero_pct'.split())
    datasets=[stack.enter_context(rio.open(p)) for p in paths]
    gp=datasets[0]
    for n,pair in enumerate([p for p in table('tight') if p['source']=='gp4'],1):
        for tag in ('i','j'):
            q=cc[pair[tag]]
            lat,lon=float(q['lat']),float(q['lon'])
            i,j=gp.index(lon,lat)
            z=gp.read(1,window=((i-400,i+400),(j-400,j+400)))
            assert z.shape==(800,800)
            labs,c=ndi.label(z==0)
            cand=np.flatnonzero(np.bincount(labs.ravel())==int(q['pixels']))
            centers=np.array(ndi.center_of_mass(z==0,labs,cand))
            offset=np.linalg.norm(centers-400,axis=1)
            assert offset.min()<1,(q,offset,cand,centers)
            mask=labs==cand[offset.argmin()]
            assert not (mask[0].any() or mask[-1].any() or mask[:,0].any() or mask[:,-1].any())
            t=gp.transform
            sx,sy=scales(lat)
            sx*=t.a
            sy*=-t.e
            # Bracket continuous GP clearance by native center samples ± half a diagonal.
            # Use a conservative angular scale margin for this short range.
            edt=ndi.distance_transform_edt(mask,sampling=(sy,sx)).max()
            margin=np.hypot(sx,sy)*.5+.3
            y,x=np.nonzero(mask)
            lon0=t.c+t.a*(x+j-400+.5)
            lat0=t.f+t.e*(y+i-400+.5)
            assert abs(lon0.mean()-lon)<.00000051 and abs(lat0.mean()-lat)<.00000051
            active=[]
            for k,ds in enumerate(datasets[1:]):
                t=ds.transform
                ix=np.floor((lon0-t.c)/t.a).astype(int)
                iy=np.floor((lat0-t.f)/t.e).astype(int)
                valid=(ix>=0)&(iy>=0)&(ix<ds.width)&(iy<ds.height)
                values=np.zeros(len(x),dtype=int)
                if valid.any():
                    a,b=ix[valid],iy[valid]
                    patch=ds.read(1,window=((b.min(),b.max()+1),(a.min(),a.max()+1)))
                    values[valid]=patch[b-b.min(),a-a.min()]
                if k==0:empty=((values==0)&valid).mean()
                active.append((values>0)&(values!=256))
            out.writerow([n,tag,pair[tag],lat,lon,len(x),round(edt-margin,2),round(edt+margin,2),
                         *[round(100*m.mean(),3) for m in active],round(100*np.any(active,axis=0).mean(),3),round(100*empty,3)])
