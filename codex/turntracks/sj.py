from PIL import Image
from io import BytesIO
from pathlib import Path
import csv,zipfile,hashlib
from pyproj import Transformer
import numpy as np
root=Path('../raw')
if not (root/'optimal.zip').exists():
 import subprocess
 subprocess.run(['curl','-fsSL','https://files.ausseabed.gov.au/survey/MH370Search_Surveys_GeoCAT_82625_GeoTIFF.zip','-o',root/'optimal.zip'],check=True)
assert hashlib.sha256((root/'optimal.zip').read_bytes()).hexdigest()=='a175f14481b106450e5a05259fe4ac6ff313e5a06b223ef1093da963c88793a4'
archive=zipfile.ZipFile(root/'optimal.zip')
names=archive.namelist()
Path('listing.txt').write_text('\n'.join(names)+'\n')
Path('catalog.htm').write_bytes(archive.read(next(k for k in names if k.endswith('htm'))))
r=[q for q in csv.DictReader(open('survey.csv'))if q['row'] in ['206','416','207','417','386']]
lon,lat=np.array([[float(x['lon']),float(x['lat'])]for x in r]).T
x,y=Transformer.from_crs(4326,32745,always_xy=True).transform(lon,lat)
out=dict(ll=np.stack([lon,lat]),row=[int(q['row'])for q in r])
for k,name in enumerate(['SJ45_40m_600dpi','SJ45_40m_600dpi_map']):
 p='SJ45/'+name
 im=Image.open(BytesIO(archive.read(p+'.tif')))
 assert im.mode=='RGB' and 'UTM_Zone_45S'in im.tag_v2[34737]
 dx,dy=im.tag_v2[33550][:2];L,T=im.tag_v2[33922][3:5]
 world=np.loadtxt(BytesIO(archive.read(p+'.tfw')))
 assert np.allclose([dx,0,0,-dy,L,T],world)
 J=np.floor((x-L)/dx).astype(int);I=np.floor((T-y)/dy).astype(int)
 out[f'grid{k}']=[dx,dy,L,T];out[f'xy{k}']=np.stack([J,I])
 out[f'sample{k}']=np.stack([np.asarray(im.crop((j-50,i-50,j+51,i+51)))for j,i in zip(J,I)])
np.savez_compressed('sj.npz',**out)
