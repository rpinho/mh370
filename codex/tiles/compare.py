"""Exploratory local texture check. No detector or location probability."""
import csv,json,math as m
import numpy as np
from pyproj import Geod
g=Geod(ellps='WGS84')
sites={f['properties']['CONTACT_RE']:f for f in json.load(open('p2.geojson'))['features']}
def data(site,layer):
    lon,lat=sites[site]['geometry']['coordinates']
    f=np.load(site+'_'+str(layer)+'.npz')
    x,y,z=f['x'],f['y'],f['z']
    dx=g.inv(lon,lat,lon+.001,lat)[2]*1000
    dy=g.inv(lon,lat,lon,lat+.001)[2]*1000
    return (x-lon)*dx,(y-lat)*dy,z
def save(name,rows):
    with open(name+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def test():
    rows=[]
    for site in ['FE0194','FE0196']:
        lon,lat=sites[site]['geometry']['coordinates']
        for layer in (0,1,2,3):
            x,y,z=data(site,layer)
            mask=(z!=0)&(z!=256)
            j,i=np.argmin(abs(x)),np.argmin(abs(y))
            radius=np.hypot(x[None,:],y[:,None])
            mind=radius[mask].min() if mask.any() else None
            edge=min(-x.min(),x.max(),-y.min(),y.max())
            rows.append(dict(site=site,layer=layer,center=z[i,j],nearest_in_crop_m=mind,edge_m=edge,dx_m=x[1]-x[0],dy_m=y[0]-y[1],
                available_100m=int(np.sum(mask&(radius<=100))),cells_100m=int(np.sum(radius<=100)),available_1km=int(np.sum(mask&(radius<=1000))),cells_1km=int(np.sum(radius<=1000))))
    save('pixels',rows)
    site='FE0196'
    x,y,z=data(site,0)
    heading=sites[site]['properties']['HEADING_D']
    s,c=m.sin(m.radians(heading)),m.cos(m.radians(heading))
    def sample(offset,side,r):
        a,b=offset*s+side*c,offset*c-side*s
        ix,iy=abs(x-a)<=1.5*r,abs(y-b)<=1.5*r
        if min(a-x.min(),x.max()-a,b-y.min(),y.max()-b)<1.5*r:return
        u,v=np.meshgrid(x[ix]-a,y[iy]-b)
        img=z[np.ix_(iy,ix)]
        d=np.hypot(u,v)
        used=d<=1.5*r
        if not np.all(img[used]>0):return
        center=d<=r
        inside=img[center];outside=img[used&~center]
        q10,q15,q90=np.percentile(inside,[10,15,90])
        dark=center&(img<q15)
        w,B=np.linalg.eigh(np.cov(np.stack((u[dark],v[dark]))))
        angle=m.degrees(m.atan2(*B[:,-1]))%180
        error=abs((angle-heading+90)%180-90)
        return dict(radius=r,along=offset,across=side,pixels=len(inside),mean=inside.mean(),std=inside.std(),p90_p10=q90-q10,
            contrast=inside.mean()-outside.mean(),abs_contrast=abs(inside.mean()-outside.mean()),dark_count=int(dark.sum()),
            axis_deg=angle,along_error=error,perpendicular_error=90-error,axis_ratio=m.sqrt(w[-1]/w[0]))
    results=[];summary=[]
    for r in [35,75]:
        core=sample(0,0,r)
        results.append(core)
        for along,across in [(0,-10),(0,10),(-10,0),(10,0)]:results.append(sample(along,across,r))
        for shift in [0,-100,100,-200,200]:
            control=[t for a in range(-700,701,50) if a!=0 and (t:=sample(a,shift,r)) is not None]
            results.extend(control)
            for k in ['std','p90_p10','abs_contrast','axis_ratio','perpendicular_error']:
                vals=np.array([row[k] for row in control])
                if len(vals):
                    summary.append(dict(radius=r,across=shift,metric=k,target=core[k],n=len(vals),median=np.median(vals),
                       below=int((vals<core[k]).sum()),equal=int((vals==core[k]).sum()),above=int((vals>core[k]).sum())))
    save('windows',results);save('comparison',summary)
if __name__=='__main__':test()
