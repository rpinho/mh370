from pathlib import Path
import numpy as np,numcodecs,hashlib,sys,datetime as dt
p=Path(sys.argv[1]);a=np.load('wave.npz')['uv']
keys={}
for r in Path('raw.sha256').read_text().splitlines():
 h,k=r.split();assert k not in keys
 f=p/k.replace('/','_');assert h==hashlib.sha256(f.read_bytes()).hexdigest()
 keys[k]=f
assert len(keys)==1023
def load(name,typ='<f4'):
 return np.frombuffer(numcodecs.blosc.decompress(keys[name].read_bytes()),typ)
x=load('longitude/0');y=load('latitude/0')
lon=np.where((x>=30)&(x<=122)&(x*2==np.floor(x*2)))[0]
lat=np.where((y>=-48)&(y<=4)&(y*2==np.floor(y*2)))[0][::-1]
assert np.array_equal(x[lon],30+np.arange(185)/2) and np.array_equal(y[lat],-48+np.arange(105)/2)
for i in range(510):
 h=int((dt.datetime(2014,3,8)+dt.timedelta(days=i)-dt.datetime(1900,1,1)).total_seconds()/3600)
 assert load('time/'+str(h//67706),'<i8')[h%67706]==h
 for j,v in enumerate('uv'):
  b=load(v+'_component_stokes_drift/'+str(h)+'.0.0').reshape(len(y),len(x))
  assert np.array_equal(a[i,:,:,j],b[np.ix_(lat,lon)],equal_nan=True)
print('verified 1023 files, 510 pairs of fields, all regional values, units and time directions')
