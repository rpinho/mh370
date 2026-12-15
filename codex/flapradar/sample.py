from prepare import *
import h5py,pyproj,csv,json
from scipy.interpolate import RegularGridInterpolator as interp
from numpy.polynomial.hermite import hermgauss
g=pyproj.Geod(ellps='WGS84')
track=np.loadtxt('timing.csv',delimiter=',',skiprows=1)
def scan(z):
 tpaths=[]
 for fn in sorted(raw.glob('Q*.0')):
  with h5py.File(fn) as f,h5py.File(str(fn)+'.cap') as a:
   n=f['Navigation'];d=f['Aquarius Data']
   x=n['beam_clon'][:].astype(float);y=n['beam_clat'][:].astype(float)
   assert (x==a['beam_clon'][:]).all() and (y==a['beam_clat'][:]).all()
   flag=np.bitwise_or.reduce(f['Aquarius Flags/radiometer_flags'][:],axis=2)
   sec=f['Block Attributes/sec'][:];hour=((int(fn.name[5:8])-67)*24+sec/3600)
   print(fn.name,'centers in box',((x>=89)&(x<=95)&(y>=-38)&(y<=-32)).sum())
   for i,b in zip(*np.where((x>=88)&(x<=96)&(y>=-39)&(y<=-31))):
    h=hour[i];assert 0<=h<168 and sec[i]>0
    loc=[track[0,1:3]]+[tuple(np.interp(h,track[:,0],track[:,j]) for j in (k,k+1)) for k in [1,3]]
    ds=[g.inv(x[i,b],y[i,b],*p)[2]/1000 for p in loc]
    if min(ds)>200: continue
    dims=[g.inv(x[i,b],y[i,b],xx,yy)[2]/1000 for xx,yy in zip(n['cellonfoot'][i,b],n['cellatfoot'][i,b])]
    v=dict(k=fn.name[:14],i=i,b=b,h=h,x=x[i,b],y=y[i,b],FD=ds[0],H=ds[1],B=ds[2],near=min(dims),far=max(dims),rf=flag[i,b],cf=a['cap_flag'][i,b],obs=d['SSS'][i,b],cap=a['SSS_cap'][i,b],sig=d['SSS_unc'][i,b])
    tpaths.append(v)
 return tpaths
def model(k,data,width,order=9):
 t,y,x,f=grid(k)
 assert 29<f.min()<f.max()<42
 m=interp((t,y,x),f)
 dx,w=hermgauss(order);dx=dx*width/(2*np.sqrt(np.log(2)))
 de,dn=np.meshgrid(dx,dx)
 hh,yy,xx=[np.array([v[c] for v in data])[:,None] for c in ('h','y','x')]
 az=np.degrees(np.arctan2(de,dn)).ravel()
 ss,tt,jj,kk=np.broadcast_arrays(yy,xx,az,np.hypot(de,dn).ravel()*1000)
 xx,yy,_=g.fwd(tt.copy(),ss.copy(),jj.copy(),kk.copy())
 return m((hh,yy,xx))@np.outer(w,w).ravel()/np.pi
if __name__=='__main__':
 data=scan(0)
 for k in 'hb':
  for width in (0,90,120,150):
   for a,z in zip(data,model(k,data,width,9 if width else 1)):
    a[k+str(width)]=z
 with open('samples.csv','w') as f:
  w=csv.DictWriter(f,list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
