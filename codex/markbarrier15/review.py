from sample import *
from scipy.ndimage import label
from scipy.spatial import cKDTree

def confirm(ds):
    # Revisit every full 100 m crossing candidate with a fine across grid.
    t=ds.transform
    rows=[]
    for row in read('dense'):
        if not int(row['full100']):continue
        i=int(row['id'])-1
        lon,lat=centers[i]
        angle,pitch=[float(fits[i][k])for k in ('fitted','pitch')]
        c=float(row['strip_axis'])
        line=np.arange(np.floor(float(row['lower_y']))-4,np.ceil(float(row['upper_y']))+5)
        x=c+np.linspace(-pitch/32,pitch/32,5001)
        a,b=xy(lon,lat,x,line[:,None],angle)
        ix,iy=((a-t.c)/t.a).astype(int),((b-t.f)/t.e).astype(int)
        pix=ds.read(1,window=Window(ix.min()-5,iy.min()-5,ix.max()-ix.min()+11,iy.max()-iy.min()+11))
        val=pix[iy-iy.min()+5,ix-ix.min()+5]
        for k in np.where((val==0).all(1))[0]:
            cells=np.unique(np.stack([iy[k],ix[k]]),axis=1)
            # A fine path is certified if even a ±0.01 pixel box around every
            # sample is zero. This covers the 0.01 m half-step by a factor >4.
            col=(a[k]-t.c)/t.a-ix.min()+5
            rw=(b[k]-t.f)/t.e-iy.min()+5
            robust=all((pix[(rw+dy).astype(int),(col+dx).astype(int)]==0).all()
                       for dx in (-.01,.01)for dy in (-.01,.01))
            rows.append([i+1,row['component'],c,line[k],cells.shape[1],int(robust),a[k,2500],b[k,2500]])
    save('fine','id component axis along distinct_pixels robust lon lat',rows)
    assert {r[0] for r in rows}=={16} and any(r[5]for r in rows)
    assert {int(r['id'])for r in read('dense')if int(r['full100'])}=={1,16}
    print('Fine mid crossings at 2 cm samples',rows)

def radii(ds):
    # Pixel-corner clearance for line points by nearest positive center with 4 m allowance.
    t=ds.transform
    rows=[]
    for r in read('bounds'):
        if r['class']!='line' or r['denominator']!='32' or int(r['upper_radius_m'])<100:continue
        i=int(r['id'])-1
        lo,la=float(r['lon']),float(r['lat'])
        j,k=ds.index(lo,la)
        lo,la=ds.xy(j,k)
        u,v=en(*centers[i],lo,la,float(fits[i]['fitted']))
        pad=200
        img=ds.read(1,window=Window(k-pad,j-pad,2*pad+1,2*pad+1))
        y,x=np.where(img>0)
        lon=t.c+(x+k-pad+.5)*t.a
        lat=t.f+(y+j-pad+.5)*t.e
        px,py=en(lo,la,lon,lat,0)
        near=np.hypot(px,py).min()
        assert near<800
        d=min(geo.inv(lo,la,a,b)[2]for a,b in excluded)
        rows.append([i+1,lo,la,r['rel_x'],d,near,near-4])
    save('line_points','id lon lat across nearest_excluded positive_center lower_radius',rows)
    print('line direct clearances',[(row[0],round(float(row[-1]),2))for row in rows])
    assert max(z[-1]for z in rows)>500

if __name__=='__main__':
    with rasterio.open('../../surveygap/raw/gp.tif')as ds:
        confirm(ds);radii(ds)
    for k in ['64','32','16']:
        band=[r for r in read('bounds')if r['class']=='mid' and r['denominator']==k]
        print('midline',k,'max bound',max(int(r['upper_radius_m'])for r in band))
    ds=read('dense')
    assert all(r['uncut']==r['single_local']=='1'for r in ds)
    print('midline crossings total',len(ds),'distinct',len(set(r['component']for r in ds)))
    for mode in ['four','eight','all']:
        a=np.array([[float(r[k])for k in 'runs censored ge100 ge200 ge400 ge800 max_width'.split()]for r in read('lengths')if r['mode']==mode])
        print(mode,'run census',a.sum(0)[:-1],a[:,-1].max())
    # Check rotation masks and phase denominators independently
    for half in (16,32,64):
        mid=[r for r in read('bins')if abs(int(r['bin'])+.5-128)<256/half]
        q=[r for r in read('rates')if r['id']=='0'and r['mode']=='four' and r['class']=='mid'and r['denominator']==str(half)][0]
        assert sum(int(r['inside4'])for r in mid)==int(q['missing'])
        assert sum(int(r['total'])-int(r['edge4'])for r in mid)==int(q['eligible'])
