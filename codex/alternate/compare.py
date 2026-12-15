"""One-way sensitivity test with shared integrator, starts, observation positions and NCEP winds."""
import trajectory as m
from controls import inside,ct
import csv,sys,hashlib,datetime as dt,re
from pathlib import Path
import numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI
from subset import queries
import winds2
def field(year,v):
 attr=('b23' if v=='u' else 'b23v') if year==2023 else v
 das=Path(attr+'.das').read_text()
 assert 'String units "m/sec"' in das and 'Float32 scale_factor 3.051851E-4' in das and 'Float32 add_offset 0.0' in das and 'Int16 _FillValue -32768' in das and 'days since 1979-01-01 00:00:00' in das
 assert 'sea_water_'+('x' if v=='u' else 'y')+'_velocity' in das
 b=Path(f'{year}_{v}.dods').read_bytes().split(b'Data:\n')[1]
 def pop(n,dtype):
  nonlocal b
  assert (np.frombuffer(b,dtype='>i4',count=2)==n).all()
  a=np.frombuffer(b,dtype=dtype,count=n,offset=8);b=b[8+a.nbytes:];return a
 vel=pop(18*101*141,'>i4').reshape((18,101,141))
 t,z,y,x=[pop(n,'>f8') for n in [18,1,101,141]]
 assert not b and np.max(abs(vel))<32768 and z[0]==2.5
 t=(t-(dt.date(2014,3,8)-dt.date(1979,1,1)).days)*24
 assert np.array_equal(t,np.arange(-12,397,24))
 assert np.allclose(x,np.linspace(87,101,141),atol=1e-5,rtol=0)
 assert np.allclose(y,np.linspace(-40,-30,101),atol=1e-5,rtol=0)
 return (t,y,x),vel*float(np.float32(3.051851e-4))
def bran(year,time_mode='linear'):
 a,u=field(year,'u');b,v=field(year,'v')
 assert all(np.array_equal(x,y) for x,y in zip(a,b))
 uv=np.stack([u,v],axis=-1)
 print('BRAN',year,'min-max m/s',uv.min(),uv.max(),'max speed',np.linalg.norm(uv,axis=-1).max(),flush=True)
 flow=RGI(a,uv,bounds_error=True)
 if time_mode=='linear':return flow
 def block(args):
  args=args.copy()
  args[:,0]=np.floor(args[:,0]/24)*24+12
  return flow(args)
 return block
def other(v):
 return re.sub(r'^(\[\d+\])\[0\](\[\d+\])',r'\1\2',winds2.file(v),flags=re.M)
model={'HYCOM':m.c,'BRAN2020':bran(2020),'BRAN2023':bran(2023)}
winds={'R1':m.w}
old=m.file;m.file=other;winds['R2']=m.make()[1];m.file=old
p=np.array([(float(r['lon']),float(r['lat'])) for r in ct])
ix=next(i for i,r in enumerate(m.obs) if r['id']=='PHR4_19')
assert len(p)==12 and ct[0]['name']=='FD0078'
names=np.repeat([a['name'] for a in ct],3)
pos=np.repeat(p,3,axis=0);wind=np.tile([0.,.012,.03],len(p))
def run():
 data=[]
 with open('comparison.csv','w') as out:
  wr=csv.writer(out);wr.writerow('model wind site windage lon lat PHR4_19_km closest closest_km closest5 closest5_km frame1_km frame2_km frame3_km frame4_km'.split())
  for name,cur in model.items():
   for wn,w in winds.items():
    m.c=cur;m.w=w
    q=m.run(pos,wind)
    assert np.isfinite(q).all()
    d=m.dist(q[:,None,:],m.coords[None,:,:])
    e=inside(q)
    for site,windage,pt,ds,ed in zip(names,wind,q,d,e):
     j=ds.argmin();k=np.where(m.level==5,ds,np.inf).argmin()
     wr.writerow([name,wn,site,windage,*pt.round(7),round(ds[ix],5),m.obs[j]['id'],round(ds[j],5),m.obs[k]['id'],round(ds[k],5),*ed.round(5)])
    print(name,wn,'FD0078 at 1.2%',q[1],d[1,ix],'km from PHR4_19, nearest of 36 D5',d[:,m.level==5].min(),'frame hits',(e.max(axis=1)>=0).sum(),flush=True)
    out.flush()
    if wn=='R1':
     a=m.dist(q,m.run(pos,wind,dt=.5));b=m.dist(pos,m.run(q,wind,t0=m.end,t1=m.start))
     print('step err',max(a),'reverse',max(b),flush=True)
if __name__=='__main__':run()
