import csv,collections,json,re
from pathlib import Path
import fitz,shapely as sh,pyproj
from audit import pages,normalize
read=lambda p:list(csv.DictReader(open(p)))
a=read('mu.csv');b=read('pdfium.csv')
assert len(a)==len(b)
d=[x for x,y in zip(a,b) if any(x[k]!=y[k] for k in x if k!='chars')]
print('records, pages incl HTML, rows different tags',len(set(x['record'] for x in a)),len(a),len(d))
for x in d:print('diff',x)
for group,select in [('all',lambda s:True),('report',lambda s:s=='final.pdf'),('annex',lambda s:s.startswith('ap') and s.endswith('.pdf')),('pdf',lambda s:s.endswith('.pdf'))]:
 t=[x for x in a if select(x['record'])]
 print(group,len(set(x['record'] for x in t)),len(t),'chars<80',sum(int(x['chars'])<80 for x in t),'operator/sensor/review/era/geo/joint',*[sum(int(x[k]) for x in t) for k in list(t[0])[3:]])
print('joint',[(x['record'],x['page']) for x in a if x['joint']=='1'])
print('decimal fragment',[(x['record'],x['page']) for x in a if x['geo']=='1'])
assert all('infinity' not in normalize(t) for f in Path('raw').glob('ap*.pdf') for t in pages(f,'mu'))
main=list(pages(Path('raw/final.pdf'),'mu'))
print('main operator', [i for i,t in enumerate(main,1) if 'oceaninfinity' in normalize(t)])
ap=re.findall(r'^((?:1|2)\.\d+[A-Z](?:-[12])?)\s*$',main[12]+main[13],re.M)
print(len(ap),'appendix titles',*ap)
assert len(ap)==49
assert '2016' in next(pages(Path('raw/ap26c.pdf'),'mu'))
for i in [23,32]:
 with fitz.open('raw/swire.pdf') as f:
  print('swire',i,'text chars',len(normalize(f[i-1].get_text())),'image_refs',[r[0] for r in f[i-1].get_images()])
assert (next(x for x in a if x['record']=='swire.pdf' and x['page']=='32'))['joint']=='0'
for n in ['sites','coverage-traced']:
 f=json.load(open('raw/oi-2018-'+n+'.geojson'))
 s=sh.union_all([sh.geometry.shape(x['geometry']) for x in f['features'] if x['properties'].get('site')=='site-1' and x['properties']['kind'] in ('covered','site')])
 for x,y in [(92.4070625,-35.8235625),(93.033461,-35.404777),(91.892377,-35.294997),(93.9794882,-34.6425687)]:
  proj=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lat_0={y} +lon_0={x} +ellps=WGS84 +units=km',always_xy=True)
  t=sh.transform(s.segmentize(.001),proj.transform,interleaved=False)
  print(n,x,y,'signed_km_positive_outside',round(t.boundary.distance(sh.Point(0,0))*(-1 if s.contains(sh.Point(x,y)) else 1),3))
