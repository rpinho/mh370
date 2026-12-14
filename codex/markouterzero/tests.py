from census import *
import rasterio
from rasterio.windows import Window
rng=np.random.default_rng(274700)
for i in range(4096):
    z=np.full((9,13),256,dtype='u2')
    z[2:7,3:10]=rng.integers(1,256,(5,7))
    z[3:6,4:9]=0
    h,p,d=analyze(z)
    assert list(h[[0,256]])==[15,82] and p[0,2]+p[2,0]==0
    assert d[0,1:256].sum()==16
    rng.shuffle(z.ravel())
    h1,p1,d1=analyze(z)
    assert np.array_equal(h,h1)
    if i==0:bad=0
    bad+=d1[0,256]>0
    sep=rng.integers(1,z.shape[0])
    l,m,n=analyze(z[:sep]);u,v,w=analyze(z[sep:])
    m+=v;n+=w
    link(z[sep-1],z[sep],m,n)
    assert np.array_equal(n,d1) and np.array_equal(p1,m)
assert bad>4000
print('4096 injected void, seam and shuffled controls',bad)
a=Tiles()
with rasterio.open(dhj) as ds:
    for i,j in rng.integers([4,4],[a.h-4,a.w-4],size=(4096,2)):
        y=ds.read(1,window=Window(j-4,i-4,9,9),masked=True)
        x=a.window(i,j,4)
        assert np.array_equal(y.data,x) and np.array_equal(np.ma.getmaskarray(y),x==256)
print('4096 raw TIFF windows and raster masks agree')
