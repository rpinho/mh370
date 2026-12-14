from extract import *
from local_data import months,full,calendar
from gauge_data import gauges
from forecast import fit,H
R=Path('../../flapwet/src')
def loadone(p,name,origin,depths):
 hdr,b=p.read_bytes().split(b'Data:\n',1)
 assert ('Int16 '+name[0]+'[').encode()in hdr
 y=int(name[1:5]);m=int(name[5:])
 assert f'ocean_{name[0]}_{y}_{m:02}.nc'.encode()in hdr
 j=0;out=[]
 for k in ['>i4','>f8','>f8','>f8','>f8']:
  a,c=np.frombuffer(b,'>i4',2,j);j+=8;assert a==c and a>0
  x=np.frombuffer(b,k,a,j);j+=x.nbytes;out.append(x)
 f,stamp,depth,lat,lon=out
 assert len(b)==j and depth.tolist()==depths
 d=(dt.date(y,m,1)-dt.date(1979,1,1)).days+.5+np.arange(calendar.monthrange(y,m)[1])
 assert np.array_equal(stamp,d),(name,stamp[0],d[0])
 assert np.allclose(lat,origin[1]+.1*np.arange(41),atol=.00001,rtol=0)
 assert np.allclose(lon,origin[0]+.1*np.arange(41),atol=.00001,rtol=0)
 assert f.min()>=-32768 and f.max()<=32767
 h=(stamp+(dt.date(1979,1,1)-dt.date(1970,1,1)).days)*24
 return h.astype(int),f.reshape(-1,len(depths),41,41)
def history(tag):
 origin=(55.5,-22) if tag=='M' else (53.5,-23)
 levels=[2.5,7.5]if tag=='G'else [2.5]
 pairs=months()if tag=='M'else gauges()if tag=='G'else [(r['name'],r['source'])for r in csv.DictReader(open(R/'sources.csv'))]
 rec={};tab=[]
 for name,url in pairs:
  p=(Path('raw') if tag=='M'else Path('gauge') if tag=='G'else R/'subset')/name
  if not p.exists()and tag!='G'and full(name).is_file():
   p=full(name)
   t,a,_,_=decode(name,p.read_bytes());h=(t*24+387288).astype(int)
   assert dt.datetime.fromtimestamp(int(h[0])*3600,dt.timezone.utc).strftime('%Y%m%d%H')==name[1:]+'0112'
   i,j=(260,255)if tag=='M'else (250,235)
   a=a[:,None,i:i+41,j:j+41]
  else:h,a=loadone(p,name,origin,levels)
  tab.append([name,str(p),url,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest()])
  assert np.all((a==-32768)==(a[0]==-32768))
  if name[0]=='u':u=a;ht=h
  else:
   assert np.array_equal(ht,h) and np.array_equal(u==-32768,a==-32768)
   block=np.stack([u,a],-1).astype('f');block[block==-32768]=np.nan;block*=.0003051851
   for t,b in zip(h,block):
    assert t not in rec;rec[t]=b
 save('manifest'+tag,'name path url bytes sha',tab)
 return rec,origin
