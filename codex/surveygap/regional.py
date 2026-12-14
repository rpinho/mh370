from study import *
def extract():
    import rasterio
    coords=[(578,676),(986,275),(1149,108),(591,474),(496,864),(515,873)]
    fn=register(32746)
    q0=centers()
    with rasterio.open('../raw/gp.tif')as s:
        windows=[]
        marks=[fn(p)for p in coords]+[fn(p.mean(axis=0))for p in q0]
        for q in marks:
            i,j=s.index(*q)
            # 6 km square, exclude zeros attached to frame edges
            a=s.read(1,window=rasterio.windows.Window(j-600,i-600,1201,1201))
            windows.append(a==0)
    Path('data/regional.z').write_bytes(zlib.compress(np.packbits(np.stack(windows)).tobytes(),9))
def check():
 g=Raster('gp');deep=Raster('tiles1');m=register(32746);fr=frame(5)
 masks=np.unpackbits(np.frombuffer(zlib.decompress(Path('data/regional.z').read_bytes()),dtype='uint8'))[:16*1201**2].reshape(16,1201,1201)
 pts=[(578,676),(986,275),(1149,108),(591,474),(496,864),(515,873)]
 coords=[m(p)for p in pts]+[m(p.mean(axis=0))for p in centers()]
 found={}
 for idx,(q,mask) in enumerate(zip(coords,masks)):
    i,j=g.index(*q)
    if idx>=6:assert np.array_equal(mask[180:1021,180:1021],g.window(i,j,420)==0)
    else:
        x,y=pts[idx]
        r,G,b=fr[y-4:y+5,x-4:x+5].transpose(2,0,1)
        print(idx,'extra',q.round(6),'peak contrast',int(np.max(np.minimum(r,b)-G)))
    cc,n=label(mask)
    sz=np.bincount(cc.ravel());sz[0]=0
    ix=np.unique(np.concatenate([cc[:,0],cc[:,-1],cc[0,:],cc[-1,:]]))
    sz[ix]=0
    if idx<6:
        print('largest bounded',sz.max(),'within 220m',sz[cc[556:645,556:645]].max())
        continue
    for code in np.nonzero(sz>=300)[0]:
        yy,xx=np.nonzero(cc==code)
        r,c=i+yy.mean()-600,j+xx.mean()-600
        lon,lat=g.lonlat(r,c)
        if not min(dist((lon,lat),q)for q in coords[6:])<2.5:continue
        key=round(float(r),1),round(float(c),1)
        d=min(dist((lon,lat),q)for q in coords[6:])*1000
        xxll,yyll=g.lonlat(i+yy-600,j+xx-600)
        ir,ic=deep.index(xxll,yyll)
        seen=sum(deep.block(y//512,x//512)[y%512,x%512]>0 for y,x in zip(ir,ic))
        found[key]=[int(sz[code]),round(float(lon),6),round(float(lat),6),round(d),int(seen)]
 print('bounded GP components >=300 detected within 2.5km of one of ten marks',len(found),'cells lon lat nearest_mark_m deep_tow_nonzero')
 assert len(found)==12 and sum(row[-1] for row in found.values())==658+405
 for v in sorted(found.values(),reverse=True):print(*v)
if __name__=='__main__':check()
