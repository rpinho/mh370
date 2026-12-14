from acquire import *
import struct,functools
from metadata import sources
zero=dt.datetime(2000,1,1)
def verify():
 count=0
 for tag in ('axes','hycom','wind','ocean','metadata'):
  for r in csv.DictReader(open(tag+'.csv')):
   path=Path(r['file']) if tag=='metadata' else raw/r['file']
   assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
   count+=1
   if tag!='metadata':continue
   a=path.read_text();link=r['url']
   if 'psl.noaa' in link:
    assert 'hours since 1800-01-01' in a and '10 m' in a and 'units "m/s"' in a and 'scale_factor' not in a
   elif 'hycom.org' in link:
    assert 'hours since 2000-01-01' in a
    for q in 'uv':
     sec=a.split('    water_'+q+' {')[1].split('}')[0]
     for key in ('units "m/s"', 'scale_factor 0.001;', 'add_offset 0.0;', '_FillValue -30000;'):assert key in sec
   else:
    assert 'days since 1979-01-01' in a
    for key in ('units "m/sec"', 'scale_factor 3.051851E-4;', 'add_offset 0.0;', '_FillValue -32768;'):assert key in a,(link,key)
 assert count==387,count
 assert set(sources())=={r['url']for r in csv.DictReader(open('metadata.csv'))}
 print('Verified',count,'files')
def unpack(data,types):
 head,b=data.split(b'Data:\n',1);out=[]
 for kind in types:
  n,m=struct.unpack_from('>ii',b)
  assert n==m and 0<n<=1050000
  a=np.frombuffer(b,'>'+kind,n,8);b=b[8+a.nbytes:]
  out.append(a.astype(float))
 assert not b
 return head.decode(),out
def hparts(s,e):
 for yr in range(s.year,e.year+1):
  lat,lon,t=load(yr);i=np.searchsorted(lon,92.25);j=np.searchsorted(lat,-35.56)
  lo=max(0,np.searchsorted(t,clock(s),'right')-1);hi=min(len(t)-1,np.searchsorted(t,clock(e)))
  for k in range(lo,hi+1,64):
   l=min(hi,k+63);name=f'h{yr}_{k}_{l}'
   head,arr=unpack((raw/name).read_bytes(),['i4','i4'])
   assert f'data/{yr}' in head and head.index('water_u[')<head.index('water_v[')
   assert all(f'[{k}:1:{l}][0:1:0][{j-60}:1:{j+60}][{i-65}:1:{i+65}]' in row['url'] for row in csv.DictReader(open('hycom.csv')) if row['file']==name)
   uv=np.stack(arr,axis=-1).reshape(l-k+1,121,131,2)*.001
   assert np.max(abs(uv))<4
   yield t[k:l+1],lat[j-60:j+61],lon[i-65:i+66],uv
def bparts(s,e,kind):
 for day,stop in split(s-dt.timedelta(hours=12),e+dt.timedelta(hours=13)):
  arr=[]
  for c in 'uv':
   name=f'{kind}{c}_{day:%Y%m%d}_{stop:%d}'
   head,(v,t,z,lat,lon)=unpack((raw/name).read_bytes(),['i4']+['f8']*4)
   assert f'BRAN20{kind}/daily/ocean_{c}_{day:%Y_%m}' in head
   assert z.tolist()==[2.5] and len(t)==stop.day-day.day+1
   assert np.array_equal(t,np.arange(len(t))+(day-dt.datetime(1979,1,1)).days+.5)
   np.testing.assert_allclose(lon,86.3+np.arange(118)/10,rtol=0,atol=.00001)
   np.testing.assert_allclose(lat,-41+np.arange(107)/10,rtol=0,atol=.00001)
   if c=='u':ref=(t,lat,lon)
   else:assert all(np.array_equal(a,b)for a,b in zip(ref,(t,lat,lon)))
   arr.append(v)
  uv=np.stack(arr,axis=-1).reshape(len(t),107,118,2)*.0003051851
  assert np.max(abs(uv))<4
  yield t*24+clock(dt.datetime(1979,1,1)),lat,lon,uv
def wparts(s,e):
 for yr in range(s.year,e.year+1):
  t0=dt.datetime(yr,1,1);t1=dt.datetime(yr+1,1,1)-dt.timedelta(hours=3)
  a=int((max(s,t0)-t0).total_seconds()/21600);b=int((min(e,t1)-t0).total_seconds()/21600)
  arr=[]
  for c in 'uv':
   text=(raw/f'{c}wnd_{yr}_{a}_{b}').read_text()
   t,y,x=[np.fromstring(row,sep=',')for row in re.findall(r'\.(?:time|lat|lon)\[\d+\]\n([^\n]+)',text)]
   assert np.array_equal(t+clock(dt.datetime(1800,1,1)),clock(t0)+np.arange(a,b+1)*6)
   if c=='u':ref=(t,y,x)
   else:assert all(np.array_equal(m,n)for m,n in zip(ref,(t,y,x)))
   v=np.full((len(t),len(y),len(x)),np.nan)
   for i,j,row in re.findall(r'^\[(\d+)\]\[(\d+)\], (.+)$',text,re.M):
    v[int(i),int(j)]=np.fromstring(row,sep=',')
   assert np.max(abs(v))<60
   arr.append(v)
  yield t+clock(dt.datetime(1800,1,1)),y[::-1],x,np.stack(arr,axis=-1)[:,::-1]
def join(g,s,e,maxstep):
 rec=list(g)
 y,x=rec[0][1:3]
 assert np.all(np.diff(y)>0) and np.all(np.diff(x)>0)
 assert all(np.array_equal(r[1],y)and np.array_equal(r[2],x)for r in rec)
 t=np.concatenate([r[0] for r in rec])-clock(s)
 v=np.concatenate([r[3] for r in rec])
 assert np.min(np.diff(t))>0
 if t[0]>0 or t[-1]<360:raise LookupError(f'time coverage {t[0]}..{t[-1]}')
 assert np.max(np.diff(t))<=maxstep
 return tuple(np.ascontiguousarray(z,float) for z in (t,y,x,v))
def fields(r):
 s,e=[stamp(r[k])for k in ['start','stop']]
 assert e-s==dt.timedelta(days=15)
 for tag,g,step in [('W',wparts(s,e),6),('H',hparts(s,e),24),('20',bparts(s,e,'20'),24),('23',bparts(s,e,'23'),24)]:
  if tag=='23' and s.year<2010: continue
  try:yield tag,join(g,s,e,step)
  except LookupError as exc:yield tag,str(exc)
if __name__=='__main__':
 verify()
 for r in csv.DictReader(open('cohort.csv')):
  print(r['id'],[(k,v if isinstance(v,str)else np.max(np.diff(v[0]))) for k,v in fields(r)])
