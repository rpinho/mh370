"""Minimal GRIB1 reader for the two pinned fields. Reject unsupported variants."""
from native import *
def num(b):return int.from_bytes(b,'big')
def signed(b):
 n=num(b);flag=1<<(len(b)*8-1)
 return -(n-flag) if n>=flag else n
def frames(data):
 p=0
 while p<len(data):
  npix=94*192
  assert data[p:p+4]==b'GRIB'and data[p+7]==1
  end=p+num(data[p+4:p+7])
  assert data[end-4:end]==b'7777'
  p+=8;d=data[p:p+28];p+=28
  assert num(d[:3])==28 and d[7]==128 and d[9]==105 and num(d[10:12])==10
  assert d[17]==1 and d[20]==10 # hour, extended forecast validity
  ref=dt.datetime(100*(d[24]-1)+d[12],*d[13:17]);lead=num(d[18:20])
  g=data[p:p+32];p+=32
  assert num(g[:3])==32 and g[5]==4 and num(g[6:8])==192 and num(g[8:10])==94 and g[27]==0
  b=data[p:end-4];p=end
  assert num(b[:3])==len(b) and b[3]>>4==0
  expo=signed(b[4:6]);rate=signed(d[26:28]);n=b[10]
  base=(-1 if b[6]&128 else 1)*16.**((b[6]&127)-64)*num(b[7:10])/2**24
  assert len(b[11:])*8-(b[3]&15)==n*npix
  q=np.unpackbits(np.frombuffer(b[11:],'u1'))[:n*npix].reshape(npix,n)
  value=(base+2.**expo*(q@(1<<np.arange(n-1,-1,-1))))*10.**(-rate)
  yield ref,lead,d[8],value.reshape(94,192)
def run():
 report=[]
 for k,code in zip('uv',(33,34)):
  p=raw/(k.upper()+'GRDhag.10.1405')
  f,t=source(k+'wnd')
  n=0;diff=[]
  for i,(ref,h,parameter,field)in enumerate(frames(p.read_bytes())):
   assert parameter==code and h==6 and ref==dt.datetime(2014,5,1)+dt.timedelta(hours=6*i)
   j=int((ref-dt.datetime(2014,1,1)).total_seconds()/21600)
   assert t[j]==np.datetime64(ref)
   other=f[k+'wnd'][j]
   diff.append(np.max(abs(other-field)))
   assert np.array_equal(np.rint(other*10),np.rint(field*10))
   n+=field.size
  assert i==123 and max(diff)<1e-5
  f.close()
  report.append(f'{p.name} all 124 10 m frames, GRIB time range 10, unit 1, lead 6 h. {n} values match at reference labels within {max(diff):.9f} m/s.')
 Path('grib.txt').write_text('\n'.join(report)+'\n')
 print('\n'.join(report))
if __name__=='__main__':run()
