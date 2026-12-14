from topology import *
from archive import gp
from pyproj import Geod
from rasterio.windows import Window
geo=Geod(ellps='WGS84')
members={r['name']:int(r['component']) for r in csv.DictReader(open('members.csv'))}
components=np.load('components.npy')
def compare():
    c=components
    ext=(c[:,1]+c[:,2])>0
    count=c[:,0]
    rows=[]
    def group(label,index):
        s=c[index,:8].sum(axis=0)
        rows.append(dict(group=label,n=index.sum(),pixels=s[0],largest=count[index].max(),
            edge256=s[1],boundary=s[2],positive_edges=s[3],frac_5=s[4]/s[3],frac_14=s[5]/s[3],
            frac_250plus=s[6]/s[3],avg=s[7]/s[3]))
    group('all',count>0)
    group('exterior',ext)
    for k in np.flatnonzero(ext):
        group('ext'+str(k),np.arange(len(count))==k)
    for k in [1,10,100,1000,5000]:
        group('enclosed_ge'+str(k),(~ext)&(count>=k))
    group('B',np.arange(len(c))==members['B'])
    idx=np.arange(len(count))!=members['B']
    group('other_enclosed_ge5000',idx&(~ext)&(count>=5000))
    for name,k in members.items():
        r0,r1,c0,c1=c[k,8:]
        if name=='A':r0,r1,c0,c1=71500,71500,61057,61057
        close=(c[:,8]<=r1+1000)&(c[:,9]>=r0-1000)&(c[:,10]<=c1+1000)&(c[:,11]>=c0-1000)
        if np.any(close&idx&~ext):group('other_enclosed_near_'+name,close&idx&~ext)
    save('groups.csv',rows)
    print('Groups of zero components',len(rows))
    tc=tcounts()
    save('tiles_group.csv',[dict(zero=bool(u),positive=bool(v),missing=bool(w),count=np.sum(((tc>0)==[u,v,w]).all(axis=1))) for u in [0,1] for v in [0,1] for w in [0,1]])
def brightness(vals):
    d=dict(n=len(vals),low_5=np.sum(vals<=5),low_14=np.sum(vals<15),high_250=np.sum(vals>=250))
    if len(vals):
        d.update(median=np.median(vals),mean=np.mean(vals),std=np.std(vals),unique=len(np.unique(vals)))
    else:d.update(median='',mean='',std='',unique=0)
    return d

def local():
    disks=[];profiles=[];runs=[];sites=[]
    a=Tiles()
    R=600
    with rasterio.open(dhj) as ds,rasterio.open(gp) as gpds:
        print('DHJ',ds.bounds,'GP',gpds.bounds)
        assert ds.crs==gpds.crs and ds.crs.to_epsg()==4326 and ds.nodata==256 and ds.count==1
        for key,(i,j) in coords(ds).items():
            lon,lat=points[key]
            assert lon<gpds.bounds.left and lat<gpds.bounds.bottom
            z=a.window(i,j,R)
            assert np.array_equal(z,ds.read(1,window=Window(j-R,i-R,2*R+1,2*R+1)))
            assert z[R,R]==0
            pos=(z>0)&(z<256)
            y,x=np.indices(z.shape)
            lonmat,latmat=ds.transform*(j+x-R+.5,i+y-R+.5)
            dist=geo.inv(np.full(z.shape,lon),np.full(z.shape,lat),lonmat,latmat)[2]
            assert min(dist.min(axis=0)[[0,-1]])>2500 and min(dist.min(axis=1)[[0,-1]])>2500
            dx=geo.inv(lon,lat,lon+ds.res[0],lat)[2]
            dy=geo.inv(lon,lat,lon,lat+ds.res[1])[2]
            flat=np.hypot((lonmat-lon)/ds.res[0]*dx,(latmat-lat)/ds.res[1]*dy)
            assert np.max(np.abs(flat[dist<2500]-dist[dist<2500]))<0.4
            k=np.where(pos,dist,np.inf).argmin()
            r,c=np.unravel_index(k,z.shape)
            assert k==np.where(pos,flat,np.inf).argmin()
            print(key,'nearest positive center',dist[r,c],z[r,c])
            bounds=ds.bounds
            bmin=min(geo.inv(lon,lat,t,u)[2] for t,u in [(lon,bounds.top),(lon,bounds.bottom),(bounds.left,lat),(bounds.right,lat)])
            sites.append(dict(site=key,row=i,col=j,code=z[R,R],lon=lon,lat=lat,dx=dx,dy=dy,nearest_m=dist[r,c],
                nearest_pos=z[r,c],row_pos=i+r-R,col_pos=j+c-R,nearest_approx_bound_axis_m=bmin))
            for m in [25,120,250,500,1000,2500]:
                selection=dist<=m
                disks.append(dict(site=key,radius_m=m,total=selection.sum(),zeros=np.sum(selection&(z==0)),
                    missing=np.sum(selection&(z==256)),**brightness(z[selection&pos])))
            for h,v in [(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]:
                n=np.arange(1,R+1)
                vals=z[R+h*n,R+v*n]
                first=np.flatnonzero(vals>0)
                u=first[0]+1 if len(first) else None
                runs.append(dict(site=key,drow=h,dcol=v,first_step=u,first_code=vals[u-1] if u else '',
                    distance_m=dist[R+h*u,R+v*u] if u else '',crop_steps=R))
            for conn in [4,8]:
                labels,n=ndi.label(z==0,ndi.generate_binary_structure(2,conn//4))
                mask=labels==labels[R,R]
                cropedge=mask[[0,-1]].any() or mask[:,[0,-1]].any()
                if not cropedge and conn==4:assert mask.sum()==components[members[key],0]
                d=ndi.distance_transform_edt(~mask)
                for scale in [130,500]:
                    keep=pos & ((x-R)**2+(y-R)**2<=scale**2)
                    for lo,hi in [(0,1),(1,2),(2,4),(4,8),(8,16),(16,32)]:
                        profiles.append(dict(site=key,connectivity=conn,cropped=bool(cropedge),mask_px=mask.sum(),radius_px=scale,
                            from_exclusive=lo,to_inclusive=hi,**brightness(z[keep&(d>lo)&(d<=hi)])))
    for f,rows in [('disks',disks),('profiles',profiles),('rays',runs),('sites',sites)]:save(f+'.csv',rows)
if __name__=='__main__':
    compare()
    local()
