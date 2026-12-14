from pathlib import Path
import calendar,datetime as dt,sys,csv,hashlib,numpy as np
from fetch import urls
start=dt.date(2014,3,8)
def parse(name,raw):
 h,b=raw.split(b'Data:\n',1)
 y=int(name[1:5]);m=int(name[-2:]);v=name[0]
 t=(dt.date(y,m,1)-start).days+.5+np.arange(calendar.monthrange(y,m)[1])
 shape=(len(t),521,921)
 assert (' '+v+'[').encode() in h
 out=[];j=0
 for k in ['>i4','>f8','>f8','>f8','>f8']:
  a,c=np.frombuffer(b,'>i4',2,j);j+=8
  assert a==c and a>0
  x=np.frombuffer(b,k,a,j);j+=x.nbytes;out.append(x)
 assert j==len(b)
 field,stamp,depth,lat,lon=out
 assert depth.tolist()==[2.5] and np.array_equal(stamp,t+(start-dt.date(1979,1,1)).days)
 assert np.allclose(lon,30+.1*np.arange(921),rtol=0,atol=.00001)
 assert np.allclose(lat,-48+.1*np.arange(521),rtol=0,atol=.00001)
 assert field.min()>=-32768 and field.max()<=32767
 return t,field.reshape(shape).astype(np.int16),lat.astype(float),lon.astype(float)
def check(folder):
 old=np.load('ocean.npz')
 original={v:old[v]for v in 'uv'}
 fields={};times=[];sources=[];mask=None
 for name,url in urls():
  p=folder/name
  if not p.exists():continue
  buf=p.read_bytes()
  t,a,y,x=parse(name,buf)
  if mask is None:mask=a[0]==-32768
  assert np.all((a==-32768)==mask)
  where=np.searchsorted(old['t'],t[::3])
  assert np.array_equal(old['t'][where],t[::3]) and np.array_equal(original[name[0]][where],a[::3,::4,::4])
  sources.append([name,url,len(buf),hashlib.sha256(buf).hexdigest(),t[0],t[-1],len(where)*131*231])
  print(name,t[0],t[-1],len(where)*131*231,flush=True)
  if name[0]=='u':times.extend(t)
  fields.setdefault(name[0],[]).append(a)
 with open('checked.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('file url bytes sha256 day0 day1 exact'.split());w.writerows(sources)
 if len(sources)!=32:return
 assert np.all(np.diff(times)==1)
 assert [x[:4]for x in sources]==[[r['file'],r['url'],int(r['bytes']),r['sha256']] for r in sorted(csv.DictReader(open('sources.csv')),key=lambda r:r['file'][1:]+r['file'][0])]
 np.save('times.npy',times)
 for v in 'uv':
  np.save(v+'.npy',np.concatenate(fields.pop(v)))
 print('ready',len(times))
if __name__=='__main__':check(Path(sys.argv[1]))
