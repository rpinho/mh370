import rasterio as rio, csv
from scipy import ndimage as ndi
from dyads import *
z=[r for r in csv.DictReader(open('components.csv')) if r['source']=='gp4' and r['edge']=='0'
    and 80<=float(r['D'])<=1000 and float(r['major'])<=4*float(r['minor'])]
z.sort(key=lambda q:-float(q['lat']))
with rio.Env(GDAL_CACHEMAX=500000000),rio.open('../../surveygap/raw/gp.tif') as ds,open('clearance.csv','w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('id lower upper under'.split())
    for q in z:
        lon,lat=float(q['lon']),float(q['lat'])
        sx,sy=scales(lat)
        sx*=ds.transform.a
        sy*=-ds.transform.e
        i,j=ds.index(lon,lat)
        for half in (96,192,384,768,1536,3072):
            i0,j0=max(i-half,0),max(j-half,0)
            window=ds.read(1,window=((i0,i+half),(j0,j+half)))
            lab,k=ndi.label(window==0)
            ids=np.flatnonzero(np.bincount(lab.ravel())==int(q['pixels']))
            select=None
            for idx in ids[ids>0]:
                y,x=np.nonzero(lab==idx)
                if x.min()==0 or x.max()==lab.shape[1]-1 or y.min()==0 or y.max()==lab.shape[0]-1:continue
                if abs(ds.transform.c+(x.mean()+j0+.5)*ds.transform.a-lon)<1.e-9 and \
                   abs(ds.transform.f+(y.mean()+i0+.5)*ds.transform.e-lat)<1.e-9:
                    select=(lab[y.min()-1:y.max()+2,x.min()-1:x.max()+2]==idx)
                    break
            if select is not None:break
        assert select is not None,q
        r=ndi.distance_transform_edt(select,sampling=(sy,sx)).max()
        # Local scale margin under 0.2% for the exercised endpoints.
        margin=.5*np.hypot(sx,sy)+.002*r+.01
        out.writerow([q['id'],round(r-margin,5),round(r+margin,5),int(r+margin<120)])
print('Audited components',len(z))
