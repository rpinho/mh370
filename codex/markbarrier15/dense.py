from sample import *
import cv2
from scipy.ndimage import label
from scipy.spatial import cKDTree
cv2.setNumThreads(1)

def verify(ds,idx,records,summary):
    t=ds.transform
    lon,lat=centers[idx]
    angle,pitch,off=[float(fits[idx][k])for k in ('fitted','pitch','offset')]
    cy,cx=ds.index(lon,lat)
    half=2270
    img=ds.read(1,window=Window(cx-half,cy-half,2*half,2*half),boundless=True,fill_value=0)
    y,x=np.where(img==0)
    rx=x+cx-half;ry=y+cy-half
    valid=(rx>=0)&(ry>=0)&(rx<ds.width)&(ry<ds.height)
    # All in-frame centers have radius below 10.3 km (< 2150 pixels on either axis here).
    valid&=(x-half)**2+(y-half)**2<2190**2
    y,x=y[valid],x[valid]
    lons=t.c+(rx[valid]+.5)*t.a;lats=t.f+(ry[valid]+.5)*t.e
    u,v=en(lon,lat,lons,lats,angle)
    # Deliberately expand the frame for disk bounds to include boundary-intersecting cells.
    big=(abs(u)<=6410)&(abs(v)>=1990)&(abs(v)<=8010)
    core=(abs(u)<=6400)&(abs(v)>=2000)&(abs(v)<=8000)
    for a,b in excluded:
        px,py=en(lon,lat,a,b,angle)
        if abs(px)<10000 and abs(py)<11000:
            d=(u-px)**2+(v-py)**2
            big &= d>2040**2
            core &= d>2050**2
    comp,_=labels.lookup(y+cy-half,x+cx-half)
    assert min(comp)>0
    # Independent local labels must coincide for every component away from crop edges.
    local,n=label(img==0)
    local_ids=local[y,x]
    edges=np.unique(np.r_[local[0],local[-1],local[:,0],local[:,-1]])
    local_unclipped=~np.isin(local_ids,edges)
    assert np.all(comp[local_unclipped]>1)
    dist=cv2.distanceTransform((img==0).astype('uint8'),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)[y,x]
    # Float distance is checked on the worst case separately by integer radius.
    bound=dist*5.2+4.01
    # Every native center within a midline/line test buffer gets a positive witness.
    near=big&(comp>1)&(abs((u-off+pitch/4)%(pitch/2)-pitch/4)<=pitch/16+5)
    if near.any():
        rim=(img>0)&(cv2.dilate((img==0).astype('uint8'),np.ones((3,3),'uint8'))>0)
        tree=cKDTree(np.argwhere(rim))
        exact=tree.query(np.column_stack((y[near],x[near])))[0]
        assert np.max(abs(exact-dist[near]))<.0001
        bound[near]=np.ceil(exact*5.2+4.01)
    for kind,delta in [('line',0),('mid',.5)]:
        strip=np.rint((u-off)/pitch-delta).astype('int32')
        rel=u-(off+(strip+delta)*pitch)
        for scale in (64,32,16):
            q=big&(comp>1)&(abs(rel)<=pitch/scale+5)
            if q.any():
                m=np.argmax(bound*q)
                up=int(np.ceil(float(bound[m])))
                # Check a real positive pixel inside the claimed upper-bound radius
                rad=int(np.ceil(dist[m]))+1
                py,px=np.where(img[y[m]-rad:y[m]+rad+1,x[m]-rad:x[m]+rad+1]>0)
                assert np.hypot(py-rad,px-rad).min()*5.2+4<=up
                summary.append([idx+1,kind,scale,q.sum(),(q&(bound>=100)).sum(),up,
                    lons[m],lats[m],rel[m],v[m],comp[m]])
            else:summary.append([idx+1,kind,scale,0,0,4,'','','','',''])
        if kind=='line':continue
        for k in np.unique(strip[core]):
            s=core&(comp>1)&(strip==k)
            ids,sub=np.unique(comp[s],return_inverse=True)
            lo=np.full(len(ids),np.inf);hi=-lo.copy()
            np.minimum.at(lo,sub,rel[s]);np.maximum.at(hi,sub,rel[s])
            for z in np.where((lo<0)&(hi>0))[0]:
                mask=s&(comp==ids[z])
                lower,upper=v[mask].min(),v[mask].max()
                c=off+(k+delta)*pitch
                uncut=bool(local_unclipped[mask].all())
                same=len(np.unique(local_ids[mask]))==1
                # One metre y increments, ~1 m across from exact strip edges.
                counts=[]
                for den in (64,32,16):
                    if min(-lo[z],hi[z])<pitch/den-5:
                        counts.append(0);continue
                    along_grid=np.arange(np.floor(lower)-4,np.ceil(upper)+5)
                    col_grid=c+np.linspace(-pitch/den,pitch/den,int(np.ceil(2*pitch/den))+1)
                    nfull=0
                    for start in range(0,len(along_grid),256):
                        a,b=xy(lon,lat,col_grid,along_grid[start:start+256,None],angle)
                        j=((a-t.c)/t.a).astype(int)-cx+half
                        i=((b-t.f)/t.e).astype(int)-cy+half
                        exact=(img[i,j]==0).all(1)
                        nfull+=int(exact.sum())
                    counts.append(nfull)
                r=np.where(mask)[0][0]
                records.append([idx+1,ids[z],c,lo[z],hi[z],lower,upper,int(uncut),int(same),
                                lons[r],lats[r],*counts])
    print(idx+1,'enclosed zeros',np.sum(core&(comp>1)),'mid sign crossings',len(records),flush=True)

if __name__=='__main__':
    records=[];summary=[]
    with rasterio.Env(GDAL_CACHEMAX=300000000),rasterio.open('../../surveygap/raw/gp.tif') as ds:
        labels=Labels(ds.height,ds.width)
        for row in range(0,ds.height,512):
            labels.feed(ds.read(1,window=Window(0,row,ds.width,min(512,ds.height-row))))
        for idx in range(18):verify(ds,idx,records,summary)
    save('dense','id component strip_axis lower_x upper_x lower_y upper_y uncut single_local lon lat full50 full100 full200',records)
    save('bounds','id class denominator zeros_padded at_least_100 upper_radius_m lon lat rel_x along component',summary)
