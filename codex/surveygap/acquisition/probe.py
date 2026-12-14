from loc import *
import rasterio,tifffile
from rasterio.windows import Window
from scipy.ndimage import distance_transform_edt as edt
files=['tiles0','tiles1','tiles2','gp']
def block(q,rad=450):
    for f in files:
        with rasterio.open('../raw/'+f+'.tif') as s:
            y,x=s.index(*q);a=s.read(1,window=Window(x-rad,y-rad,rad*2+1,rad*2+1))
            print(f,'center',a[rad,rad],'nodata',s.nodata,'minmax',a.min(),a.max(),'nonzero',np.mean((a!=0)&(a!=256)).round(4),'zero',np.mean(a==0).round(3),'256',np.mean(a==256).round(3))
m=register(32746)
for i,v in enumerate(centers()):
 q=m(v.mean(axis=0));print(i,q);block(q,120)
