from pathlib import Path
import numpy as np,cv2, rasterio, pyproj, shapely as sh, pymupdf, json
cv2.setNumThreads(1)
nav=Path('../../marknav/src')
images=[cv2.imread(str(nav/f)) for f in ['hes69.jpeg','clean.png']]
def grid(source='ETO'):
    if source=='ETO':
        # latitude -45..-20, lon 78..122
        data=(nav/'eto.dods').read_bytes().split(b'Data:\n')[1]
        a=np.frombuffer(data,offset=8,count=1501*2641,dtype='>f4').reshape(1501,2641)
        return a[::-1].astype('f')
    tiles=[]
    for i in (30,60):
        row=[]
        for j in (60,90,120):
            with rasterio.open(nav/f'S{i}E{j:03}.earth_relief_01m_g.jp2') as f:row.append(f.read(1)[:1800,:1800])
        tiles.append(np.hstack(row))
    return np.vstack(tiles)[1200:2701,1080:3721].astype('f')
def ref(source='ETO'):
    a=grid(source)
    a=cv2.GaussianBlur(a,(0,0),1.5)
    dy,dx=np.gradient(a)
    return a,dx,dy
def blur(a,r):return cv2.GaussianBlur(a,(0,0),r)
def hp(a,r):
    h=a-blur(a,r)
    return h/np.sqrt(blur(h*h,r)+.1)
