from engine import *
import rasterio
from rasterio.windows import Window

fits=read('../../marklines15/src/fit')
pair=read('../../marklines15/src/pairs')
centers=[(float(r['lon']),float(r['lat']))for r in pair]
excluded=centers+[(float(r['test_lon']),float(r['test_lat']))for r in read('../../markfullscan/src/primary_refined')]
assert len(excluded)==45 and len(centers)==len(fits)==18
dx=2.5
x=np.arange(-6400+dx/2,6400,dx)
fields='total positive edge4 edge8 inside4 inside8 all100 all200 inside100 inside200 diag100 diag200 intensity gradients absdiff'

def en(lon,lat,a,b,angle):
    az,_,d=geo.inv(*np.broadcast_arrays(lon,lat,a,b))
    return d*np.sin(np.deg2rad(az-angle)),d*np.cos(np.deg2rad(az-angle))

def xy(lon,lat,x,y,angle):
    az=np.rad2deg(np.arctan2(x,y))+angle
    return geo.fwd(np.full_like(az,lon),np.full_like(az,lat),az,np.hypot(x,y))[:2]

def windows(across,offset,pitch,delta,half):
    ctr=offset+(np.arange(-5,6)+delta)*pitch
    ok=(ctr-half*pitch>=-6400)&(ctr+half*pitch<=6400)
    return ctr[ok],np.searchsorted(across,ctr[ok,None]+np.array([-1,1])*half*pitch)

def collect(ds,labels,seen,idx,ys,rows):
    fit=fits[idx]
    assert int(fit['id'])==idx+1
    lon,lat=centers[idx]
    angle,pitch,off=[float(fit[k])for k in ('fitted','pitch','offset')]
    lo,la=xy(lon,lat,x,ys[:,None],angle)
    t=ds.transform
    col=((lo-t.c)/t.a).astype('i')
    row=((la-t.f)/t.e).astype('i')
    inside=(lo>=t.c)&(la<=t.f)&(row<ds.height)&(col<ds.width)
    row[~inside]=col[~inside]=-1
    key=row.astype('int64')*ds.width+col
    k,j,inv=np.unique(key,return_index=True,return_inverse=True)
    inv=inv.reshape(key.shape)
    ix=np.maximum(col.ravel()[j],0)
    iy=np.maximum(row.ravel()[j],0)
    here=k>=0
    # Exact native centers. Extra 50 m buffer exceeds cell radius and projection curvature.
    u,v=en(lon,lat,t.c+(ix+.5)*t.a,t.f+(iy+.5)*t.e,angle)
    use=here.copy()
    for a,b in excluded:
        px,py=en(lon,lat,a,b,angle)
        if abs(px)<10000 and abs(py)<11000:use&=(u-px)**2+(v-py)**2>2050**2
    old=(seen[k//8]&(1<<(k%8)))>0
    keep=use&~old
    np.bitwise_or.at(seen,k[keep]//8,(1<<(k[keep]%8)).astype('uint8'))
    rows['audit'].append([idx+1,key.size,inside.sum(),here.sum(),(here&~use).sum(),(use&old).sum(),keep.sum()])
    # Read native values and two forward neighbors for texture.
    l,r=ix[here].min(),ix[here].max()
    top,bot=iy[here].min(),iy[here].max()
    img=ds.read(1,window=Window(l,top,r-l+2,bot-top+2),boundless=True,fill_value=0)
    xx,yy=np.maximum(ix-l,0),np.maximum(iy-top,0)
    amp=img[yy,xx].astype('i')
    grad=np.zeros_like(amp)
    count=np.zeros_like(amp)
    for b in [img[yy+1,xx],img[yy,xx+1]]:
        ok=(amp>0)&(b>0)
        grad+=abs(amp-b)*ok
        count+=ok
    four,eight=labels.lookup(iy,ix)
    assert np.array_equal(four[here]==0,amp[here]>0)
    assert not np.any((four==1)&(eight!=1))
    phase=(u-off)/pitch
    phase_bin=np.floor((phase[keep]%1)*256).astype(int)
    feature=[np.ones_like(amp),amp>0,four==1,eight==1,four>1,eight>1]
    valid=use[inv]
    # Keep all nominal opportunities on the sampled paths. Runs respect site masks.
    for tag,lab in [('all',four),('four',four),('eight',eight)]:
        zero=(lab>=(1 if tag=='all'else 2))[inv]
        usable=valid if tag=='all' else valid&(lab[inv]!=1)
        i,a,b=runs(zero&usable)
        cens=(a==0)|(b==len(x))|~usable[i,np.maximum(0,a-1)]|~usable[i,np.minimum(len(x)-1,b)]
        lengths=(b-a)*dx
        rows['lengths'].append([idx+1,tag,len(i),cens.sum(),*(int((lengths>=d).sum())for d in [100,200,400,800]),lengths.max(initial=0)])
        wall=np.zeros((len(ys),len(x)+1),dtype='int32')
        wall[i,a]=b-a
        np.add.at(wall,(i,b),a-b)
        widths=np.cumsum(wall[:,:-1],axis=1)*dx
        assert np.array_equal(widths>0,zero&usable)
        for d in [100,200]:
            feature.append(widths.ravel()[j]>=d)
        for kind,delta in [('line',0),('mid',.5),('quarter',.25),('quarter',-.25),('off',.125),('off',-.125),('off',.375),('off',-.375)]:
            for scale in (64,32,16):
                ctr,win=windows(x,off,pitch,delta,1/scale)
                stats=spans(zero,usable,win)
                if tag!='all':
                    ids=use&(lab>1)
                    components,comp=np.unique(lab[ids],return_inverse=True)
                    left=np.full(len(components),np.inf);right=-left.copy()
                    np.minimum.at(left,comp,u[ids]);np.maximum.at(right,comp,u[ids])
                    crossing=(left[:,None]<ctr-pitch/scale)&(right[:,None]>ctr+pitch/scale)
                    for cc,tt in zip(*np.where(crossing)):
                        rows['bridges'].append([idx+1,tag,kind,scale,components[cc],ctr[tt],left[cc],right[cc]])
                rows['span'].append([idx+1,tag,kind,delta,scale,*stats])
                if stats[-1] and tag=='four' and kind in ('line','mid'):
                    for center,(a0,b0)in zip(ctr,win):
                        for rr in np.where(np.all((zero&usable)[:,a0:b0],axis=1))[0]:
                            ids=np.unique(lab[inv[rr,a0:b0]])
                            rows['witness'].append([idx+1,kind,scale,center,ys[rr],len(ids),ids[0],np.min(widths[rr,a0:b0])])
    feature.extend([amp,count,grad])
    z=np.stack([np.bincount(phase_bin,arr[keep],minlength=256).astype('int64')for arr in feature],axis=1)
    assert z.shape==(256,len(fields.split())) and z[:,0].sum()==keep.sum()
    assert (z[:,0]==z[:,1]+z[:,2]+z[:,4]).all()
    rows['bins'].extend([[idx+1,j,*r]for j,r in enumerate(z)])
    print(idx+1,'distinct',keep.sum(),'positive',z[:,1].sum(),'exterior',z[:,2].sum(),'interior',z[:,4].sum(),flush=True)

def main():
    headers=dict(audit='id draws inbounds unique excluded duplicate retained',
      lengths='id mode runs censored ge100 ge200 ge400 ge800 max_width',
      span='id mode class phase denominator nominal eligible partial_mask any_missing full_missing',
      bridges='id mode class denominator component strip_axis min_across max_across',
      witness='id class denominator strip_axis along components first_id width',
      bins='id bin '+fields)
    rows={k:[]for k in headers}
    rng=np.random.default_rng(82976)
    with rasterio.Env(GDAL_CACHEMAX=300000000),rasterio.open('../../surveygap/raw/gp.tif') as ds:
        labels=Labels(ds.height,ds.width)
        for row in range(0,ds.height,512):
            a=ds.read(1,window=Window(0,row,ds.width,min(512,ds.height-row)))
            labels.feed(a)
        h=labels.hist()
        save('codes','code count',[(i,c)for i,c in enumerate(h)if c])
        print('codes',h[0],h[1:].sum(),h[256],np.nonzero(h)[0][-1],flush=True)
        seen=np.zeros((ds.height*ds.width+7)//8,'uint8')
        for idx in range(18):
            y=2000+(np.arange(128)+rng.uniform(.15,.85,(2,128)))*6000/128
            collect(ds,labels,seen,idx,np.r_[-y[0],y[1]],rows)
    for name,title in headers.items():save(name,title,rows[name])
if __name__=='__main__':main()
