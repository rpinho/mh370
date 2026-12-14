import sys,zlib,hashlib,csv
from tags import *
from pyproj import Transformer
def sites():
 rows={r['site']:(float(r['lon']),float(r['lat'])) for r in csv.DictReader(open('sites.csv')) if r['site'] in ('A','B','C','FE0194','FE0196')}
 rows.update({r['id']:(float(r['lon']),float(r['lat']))for r in csv.DictReader(open('samples.csv'))if r['old_keep']=='1'})
 assert len(rows)==22
 return rows
if __name__=='__main__':
 stem=sys.argv[1];data=Path(stem+'.tif').read_bytes()
 assert hashlib.sha256(data).hexdigest()=='247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e'
 t=next(pages(stem));assert t[259][0]==8 and t[317][0]==1 and t[339][0]==3 and t[322][0]==512 and b'Pseudo-Mercator' in bytes(t[34737])
 tr=Transformer.from_crs(4326,3857,always_xy=True)
 x0,y0=t[33922][3:5];s=t[33550][0];n=(int(t[256][0])+511)//512
 print('projected pixel',s)
 out={}
 for key,(lon,lat)in sites().items():
  x,y=tr.transform(lon,lat)
  i,j=int((x-x0)//s)-40,int((y0-y)//s)-40
  u,v=np.meshgrid(np.arange(i,i+81),np.arange(j,j+81))
  z=np.zeros(u.shape);idx=v//512*n+u//512
  for b in np.unique(idx):
   start,size=int(t[324][b]),int(t[325][b]);raw=np.frombuffer(zlib.decompress(data[start:start+size]),dtype='<f4').reshape(512,512)
   ok=idx==b;z[ok]=raw[v[ok]%512,u[ok]%512]
  z[(z< -10000)|(z>=0)]=np.nan
  out[key]=z;out[key+'info']=np.array([x0+(i+.5)*s,y0-(j+.5)*s,s])
 np.savez_compressed('local.npz',**out)
