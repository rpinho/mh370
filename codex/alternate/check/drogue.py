from compare import *
from sensitivity import save
def read(year,v):
 b=Path(f'{year}_{v}_15.dods').read_bytes().split(b'Data:\n')[1]
 def take(n,dtype):
  nonlocal b
  assert (np.frombuffer(b,dtype='>i4',count=2)==n).all()
  a=np.frombuffer(b,dtype=dtype,count=n,offset=8);b=b[8+a.nbytes:];return a
 velocity=take(12*2*81*81,'>i4').reshape((12,2,81,81))
 t,z,y,x=[take(n,'>f8') for n in [12,2,81,81]]
 assert not b and np.max(abs(velocity))<32768
 assert z[0]==12.5 and np.isclose(z[1],17.515390396)
 t=(t-(dt.date(2014,3,8)-dt.date(1979,1,1)).days)*24
 assert np.array_equal(t,np.arange(-12,253,24)) and np.allclose(y,np.linspace(-36,-28,81),atol=1e-5,rtol=0) and np.allclose(x,np.linspace(95,103,81),atol=1e-5,rtol=0)
 alpha=(15-z[0])/(z[1]-z[0])
 return (t,y,x),((1-alpha)*velocity[:,0]+alpha*velocity[:,1])*float(np.float32(3.051851e-4))
def main():
 result=[]
 for year in [2020,2023]:
  a,u=read(year,'u');b,v=read(year,'v')
  assert all(np.array_equal(x,y) for x,y in zip(a,b))
  cur=RGI(a,np.stack([u,v],axis=-1),bounds_error=True)
  m.c=cur;m.w=winds['R1']
  for row in csv.DictReader(open('buoys.csv')):
   if row['layer']!='drogue':continue
   pos=np.array([[float(row['start_lon']),float(row['start_lat'])]])
   target=np.array([[float(row['obs_lon']),float(row['obs_lat'])]])
   time=24*int(row['days'])
   q=m.run(pos,np.zeros(1),t0=0.,t1=time,dt=.5)[0]
   b=m.run(pos,np.zeros(1),t0=0.,t1=time,dt=.25)[0]
   assert np.isfinite(q).all()
   result.append(dict(ID=row['ID'],model=f'BRAN{year}',days=row['days'],lon_pred=round(q[0],6),lat_pred=round(q[1],6),error_km=round(m.dist(q,target)[0],3),stationary_km=round(float(row['stationary_km']),3),step_km=round(m.dist(q,b),5),hycom_independent_km=row['error_km']))
 save('drifter15.csv',result)
if __name__=='__main__':main()
