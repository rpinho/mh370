"""Optional refresh of coverage outlines and historical ship observations. No raw tracks are redistributed."""
from csiro import *
import subprocess
def sources():
 sha='3e88c149b2a5e3a6bc64f89bc598e380b1e4585f'
 urls={'areas.geojson':'https://mh370map.com/data/search_areas.geojson'}
 for k,count in [('sc',4),('phase',3)]:
  for i in range(1,count+1):urls[f'{k}{i}.js']=f'https://raw.githubusercontent.com/trise5631/trise5631.github.io/{sha}/{k}{i}.js'
 return urls
def main():
 hashes={}
 for name,url in sources().items():
  p=root/'north'/name
  if not p.exists():subprocess.run(['curl','-fsSL',url,'-o',str(p)],check=True)
  hashes[name]=hashlib.sha256(p.read_bytes()).hexdigest()
 f=Path('historical.json')
 if f.exists():assert json.load(open(f))==hashes,'Historic input changed.'
 else:f.write_text(json.dumps(hashes,indent=2))
 history()
 fs=json.load(open(root/'north'/'areas.geojson'))['features']
 out=[]
 for j,row in enumerate(read('challenge5'),1):
  x,y=float(row['lon']),float(row['lat']);tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',always_xy=True);p=sh.Point(0,0)
  item=dict(rank=j,lon=x,lat=y)
  for k,i in [('ATSB',0),('site1',6),('ops25',25)]:
   g=sh.transform(sh.segmentize(sh.geometry.shape(fs[i]['geometry']),.01),tr.transform,interleaved=False)
   item[k]=round(g.boundary.distance(p)*(-1 if g.covers(p) else 1)/1000,3)
  out.append(item)
 save('masks',out)
if __name__=='__main__':main()
