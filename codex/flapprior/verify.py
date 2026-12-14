import csv,json,hashlib,re,struct,datetime as dt
from pathlib import Path
import numpy as np,pymupdf
d=Path('../raw')
meta=json.load(open(d/'record.json'))
assert meta['id']==json.load(open(d/'latest.json'))['id']==20263776
for r in meta['files']:
 assert r['checksum']=='md5:'+hashlib.md5((d/r['key']).read_bytes()).hexdigest()
doc=pymupdf.open(next(d.glob('MH370_CSS*.pdf')))
w=doc[7].get_text('words')
for label,val in [('Building','92.8'),('CO-PEAK','90.8')]:
 y,=[t[1]for t in w if t[4]==label]
 assert any(abs(t[1]-y)<1 and 375<t[0]<399 and t[4]==val for t in w)
for r in csv.DictReader(open(next(d.glob('*Table2*.csv')))):
 x,y=float(r['Pre_Mean']),float(r['Post_Mean']); v=float(r['Pct_Delta'].strip('%'))
 print(r['Variable'],round((y/x-1)*100,4),v)
def unpack(buf):
 h,a=buf.split(b'Data:\n')
 assert b'Int16 poc[lat = 48][lon = 120]' in h
 pieces=[]
 for n,k in [(5760,'i'),(48,'f'),(120,'f')]:
  assert struct.unpack_from('>ii',a)==(n,n)
  pieces.append(np.array(struct.unpack_from('>'+str(n)+k,a,8)))
  a=a[8+4*n:]
 assert len(a)==0
 b,y,x=pieces
 assert np.max(abs(y-(-37-(np.arange(48)+.5)/24)))<2e-5 and np.max(abs(x-(89+(np.arange(120)+.5)/24)))<2e-5
 valid=(b!=-32767)
 assert np.all((b[valid]>=-32000)&(b[valid]<=-27000))
 return np.where(valid,(b+32000)/5,np.nan).reshape(48,120),np.cos(np.radians(y))[:,None]
source=Path('../../flapcarbon/raw')
out=[]
for yr in [2013,2014]:
 v=[]
 for i in [65,73,81,89,97]:
  path=source/f'{yr}{i:03}.dods';b=path.read_bytes();meta=path.with_suffix('.das').read_text()
  assert all(q in meta for q in ['R2022.0','scale_factor 0.200000003','add_offset 6400.00000','_FillValue -32767'])
  date=dt.date(yr,1,1)+dt.timedelta(days=i-1)
  assert date.strftime('%Y%m%d').encode()in b[:240]
  x,c=unpack(b);v.append(x)
  out.append([yr,i,np.isfinite(x).sum(),round(np.nanmean(x),4),round(np.nansum(x*c)/np.nansum(c*np.isfinite(x)),4),hashlib.sha256(b).hexdigest()])
 v=np.stack(v);mask=np.isfinite(v[1])&np.isfinite(v[2]);print(yr,'pair',mask.sum(),v[1:3,mask].mean(1))
 mask=np.isfinite(v).all(0);print('all',mask.sum(),v[:,mask].mean(1))
with open('source.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('year start_day count mean weighted sha256'.split());w.writerows(out)
