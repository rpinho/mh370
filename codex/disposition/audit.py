from pathlib import Path
import csv,re,json,hashlib
import numpy as np
import pymupdf
from PIL import Image
from io import BytesIO
from pyproj import Geod
from scipy.spatial import cKDTree
from scipy.ndimage import label

d=Geod(ellps='WGS84')
def nm(a,b):return d.inv(*a,*b)[2]/1852
def table(name,data):
 with open(name,'w') as f:
  w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
def map66(tol=0):
 doc=pymupdf.open('2017c.pdf')
 p=doc[99];img=doc.extract_image(p.get_images()[0][0])['image']
 assert hashlib.sha256(img).hexdigest()==hashlib.sha256(Path('map.jpg').read_bytes()).hexdigest() if Path('map.jpg').exists() else True
 rgb=np.asarray(Image.open(BytesIO(img))).astype(float)
 assert rgb.shape==(1049,1208,3)
 r,g,b=rgb.transpose(2,0,1)
 masks=dict(blue=(b>175+tol)&(b-g>60+tol)&(r<55-tol)&(g>55+tol),green=(g>110+tol)&(g-r>50+tol)&(b<60-tol),purple=(r<110)&(g<60)&(b>70)&(b-g>45)&(b-r>15))
 trees={}
 for k,m in masks.items():
  m[714:,862:]=False
  z,n=label(m);bins=np.bincount(z.ravel());bins[0]=0
  m=bins[z]>=(30 if k!='purple' else 3)
  trees[k]=cKDTree(np.argwhere(m)[:,::-1])
 return trees
def xy(lon,lat): # graticule ticks read in native JPEG pixel coordinates
 return np.array([np.interp(lon,np.arange(86,99,2),[149,313,477,641,805,969,1133]) if lon>=86 else 149+82*(lon-86),np.interp(-lat,[32,34,36,38,40],[148,343,542,747,957])])
def matches(s,k,variants=False):
 p='(?<![A-Z0-9])'+'[- _]*'.join(re.findall('[A-Z]+|[0-9]+',k.upper()))+('[AB]?' if variants else '')+'(?![A-Z0-9])'
 return ','.join(str(i) for i,q in enumerate(s,1) if re.search(p,q.upper()))
def process():
 rows=json.load(open('p2.geojson'))['features'];eg={f['properties']['CONTACT_RE']:f['properties'] for f in json.load(open('loc.geojson'))['features']}
 assert len(rows)==43 and len(eg)==12
 docs={year:[p.get_text() for p in pymupdf.open(file)] for year,file in [('AUS','2017c.pdf'),('MYS','2018.pdf')]}
 trees=map66()
 alt=[map66(i) for i in (-10,0,10)]
 out=[]
 for f in rows:
  p=f['properties'];c=f['geometry']['coordinates'];ref=p['CONTACT_RE'];name=ref.split('_')[0];LL=xy(*c)
  reac=(p['Reacquisit'] or '').strip().replace('<Null>','')
  method='+'.join(k for k in ['AUV','ROV'] if k in reac) or 'unmarked'
  ag=eg.get(ref,{})
  desc=ag.get('CONTACT_DE') or p['CONTACT_DE']
  obj=re.match(r'^(GEOLOGY|SHIPWRECK#\d|STEEL CABLE|OIL DRUM)',desc.upper())
  dst={k:round(float(t.query(LL)[0]),2) for k,t in trees.items()}
  hd={k+'_PDF_pages':matches(v,name) for k,v in docs.items()}
  hd.update({k+'_AB_or_primary_pages':matches(v,name,True) for k,v in docs.items()})
  dist=nm(c,[95.3,-33.177])
  gap=[min(float(t[k].query(LL)[0]) for k in ('blue','green')) for t in alt]
  line=(p['ACOUSTIC_S'] or '').split(chr(92))[-1]
  nearest=min((nm(c,n['geometry']['coordinates'])*1.852,n['properties']['CONTACT_RE'].split('_')[0]) for n in rows if n is not f and ('AUV' in n['properties']['Reacquisit'] or 'ROV' in n['properties']['Reacquisit']))
  o=dict(id=name,contact=ref,alias=p['CONTACT_NA'],level=p['CONTACT_CL'],lat=round(c[1],7),lon=round(c[0],7),raw_time=p['TIME'],source_file=line,ping=p['PING_NO'],method=method,field=reac,identified=obj.group(0) if obj else '',illustrated=bool(ag),**hd,GA2022_NM=round(dist,3),GA2022_in_circle=dist<=40,other_marked_km=round(nearest[0],3),other_marked_id=nearest[1],min_alt_gap=round(min(gap),2),max_alt_gap=round(max(gap),2),fig66_x=round(LL[0],2),fig66_y=round(LL[1],2),**{k+'_pixel_gap':v for k,v in dst.items()})
  out.append(o)
  print(name,method,o['identified'],round(dist,1),*dst.values(),hd['AUS_PDF_pages'],hd['MYS_PDF_pages'])
 table('audit.csv',out)
 assert len([x for x in out if x['method']=='unmarked'])==13
 for g in [.8,1,3,5,10]:
  print('screen',g,'px')
  for tag in ['min_alt_gap','max_alt_gap']:
   print(tag,'#marked farther',sum(x[tag]>g for x in out if x['method']!='unmarked'),'#blank farther',sum(x[tag]>g for x in out if x['method']=='unmarked'))
 print('FE0194/6 separation km',1.852*nm(rows[-1]['geometry']['coordinates'],rows[-2]['geometry']['coordinates']))
if __name__=='__main__':process()
