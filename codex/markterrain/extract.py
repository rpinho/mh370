import numpy as np,hashlib,json,rasterio,pyproj,zlib,zipfile
from pathlib import Path
from tags import pages
def main():
 origin=Path('../../records')
 src=origin/'grid.tif'
 file=src.read_bytes()
 sha=lambda v:hashlib.sha256(v).hexdigest()
 assert sha(file)=='247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e'
 with zipfile.ZipFile(origin/'GA.zip') as z:
  assert z.read('Southern_Indian_Ocean__MH370__Bathymetry_2017_150m_MSL_cog.tif')==file
  link=z.read('metadata.txt').decode()
 print(link)
 points=np.array([q['centroid_deg'] for q in json.loads(Path('summary.txt').read_text().split('\n',2)[2])])
 with rasterio.open(src)as src1:
  assert src1.crs.to_epsg()==3857 and src1.tags()['AREA_OR_POINT']=='Area'
  assert src1.count==1 and src1.dtypes==('float32',)and src1.nodata< -1e36
  tr=src1.transform
  assert tuple(tr)[:6]==(150,0,8835300,0,-150,-1065000)
  x,y=pyproj.Transformer.from_crs(4326,3857,always_xy=True).transform(*points.T)
  j,i=(~tr)*(x,y)
  c0,r0=np.floor([min(j),min(i)]).astype(int)-70
  w,k=np.ceil([max(j)-c0,max(i)-r0]).astype(int)+70
  data=src1.read(1,window=((r0,r0+k),(c0,c0+w)))
  print(data.shape)
 t=next(pages(origin/'grid'))
 assert np.allclose(t[33922][3:5],[tr.c,tr.f]) and np.all(t[33550][:2]==150)
 assert t[259][0]==8 and t[317][0]==1 and t[339][0]==3 and t[322][0]==512
 n=(int(t[256][0])+511)//512
 idx=np.arange(r0,r0+k);idy=np.arange(c0,c0+w)
 I,J=np.meshgrid(idx,idy,indexing='ij')
 ids=(I//512)*n+J//512;parts={};blob=b''
 for key in np.unique(ids):
  off,size=int(t[324][key]),int(t[325][key])
  raw=file[off:off+size];z=np.frombuffer(zlib.decompress(raw),'<f4').reshape(512,512)
  valid=ids==key
  assert np.array_equal(z[I[valid]%512,J[valid]%512],data[valid])
  parts[str(key)]=[len(blob),off,size,sha(raw)]
  blob+=raw
 Path('ga.blocks').write_bytes(blob)
 info=dict(source='https://files.ausseabed.gov.au/survey/Southern%20Indian%20Ocean%20(MH370)%20Bathymetry%202017%20150m.zip',sha256zip=sha((origin/'GA.zip').read_bytes()),sha256tiff=sha(file),link=link,tilecols=int(n),blocks=parts,bounds=list(map(int,[r0,c0,k,w])),transform=list(tr)[:6],sha256subset=sha(data.tobytes()))
 Path('meta.json').write_text(json.dumps(info,indent=2)+'\n')
if __name__=='__main__':main()
