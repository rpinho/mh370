from grid import *
import hashlib
def main():
    rng=np.random.default_rng(30188)
    union=np.zeros((H,W),'u1')
    f=np.zeros_like(union)
    stats=[]
    for k,path in enumerate(paths):
        f.fill(0)
        with rio.open(path) as ds,open(path,'rb') as stream:
            h,w=ds.shape
            t=ds.transform
            assert t.a>0>t.e and t.b==t.d==0 and ds.crs.to_epsg()==4326
            assert ds.tags()['AREA_OR_POINT']=='Area'
            assert t.c>X and t.c+w*t.a<X+W*dx and -t.f>Y and -t.f-h*t.e<Y+H*dy
            xs=overlap(X,dx,W,t.c,t.a)
            ys=overlap(Y,dy,H,-t.f,-t.e)
            n=((w+511)//512)*((h+511)//512)
            checks=set(rng.choice(n,1024,replace=False))
            nonconstant=0
            for j,(arr,(a,b),(y,x),const) in enumerate(readtiles(stream,h,w)):
                if j in checks:
                    native=ds.read(1,window=((y,y+a),(x,x+b)))
                    assert np.array_equal(native,arr[:a,:b])
                if const<0:nonconstant+=1
                mark(arr,(a,b),(y,x),ys,xs,f,const)
            assert j+1==n
            combine(union,f,ys,xs,h,w,k==1)
            print(k,'tiles',n,'processed without constant shortcut',nonconstant,'comparisons',len(checks),flush=True)
            stats.append(dict(shape=[h,w],affine=list(t)[:6],tiles=n,nonconstant=nonconstant,checked=len(checks)))
    np.save('tmp/union',union)
    with open('metadata.json','w') as f:
        json.dump(dict(grid=[X,Y,dx,dy,H,W],hash=hashlib.sha256(union).hexdigest(),files=stats),f,indent=1)
if __name__=='__main__':
    with rio.Env(GDAL_CACHEMAX=64000000,PROJ_NETWORK='OFF'):main()
