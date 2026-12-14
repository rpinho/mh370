from pathlib import Path
import h5py,sys,hashlib,csv
import numpy as np
from scipy.ndimage import maximum_filter
from pyproj import Geod
g=Geod(ellps='WGS84')
y0,x0=5.3686,94.1292
def read(p):
 fs=sorted(p.glob('VNP02DNB*.nc'));assert len(fs)==18
 idx=np.mgrid[-5:6,-5:6];ring=np.max(abs(idx),axis=0)>2
 rng=np.random.default_rng(2014066)
 tables=[]; hashes=[]
 def block(a,i,j):
  return a[i[:,None,None]+idx[0],j[:,None,None]+idx[1]]
 for f in fs:
  key=f.name.split('.')[1];d=int(key[-3:]);k=f.name.split('.')[2]
  h,=p.glob('VNP03DNB.'+key+'.'+k+'.*.nc')
  for item in (f,h):
   with open(item,'rb')as br:
    hashes.append(hashlib.file_digest(br,'sha256').hexdigest()+'  '+item.name)
  with h5py.File(f,'r')as l,h5py.File(h,'r')as o:
   og=o['geolocation_data'];lg=l['observation_data']
   assert np.allclose(l['scan_line_attributes/ev_mid_time'][:],o['scan_line_attributes/ev_mid_time'][:],rtol=0,atol=.01)
   lon=og['longitude'][:];lat=og['latitude'][:]
   dist=np.hypot((lat-y0)*110.58,(lon-x0)*110.83)
   ii,jj=np.unravel_index(np.argmin(dist),dist.shape)
   assert dist[ii,jj]<1
   side=o['scan_line_attributes/HAM_side'][:];time=o['scan_line_attributes/ev_mid_time'][:]
   sq=l['scan_line_attributes/scan_quality_flags'][:];gq=o['scan_line_attributes/scan_quality'][:]
   a=lg['DNB_observations'][:];q=lg['DNB_quality_flags'][:]
   qg=og['quality_flag'][:]; land=og['land_water_mask'][:]
   z=og['sensor_zenith'][:];az=og['sensor_azimuth'][:];moon=og['lunar_zenith'][:]
   sea=(land==0)|(land==6)|(land==7)
   good=(q==0)&(qg==0)&sea&(a>=0)&(a<.04)
   good[:5]=False;good[-5:]=False;good[:,:5]=False;good[:,-5:]=False
   # All detector positions at the reported column and row modulo 16.
   I=np.arange(9,len(a)-5,16);J=I*0+1310
   groups=[('near',*np.where(dist<=1.02)),('channel',I,J)]
   m=good&(dist<510)
   i,j=np.where(m)
   r0,r1,c0,c1=i.min(),i.max()+1,j.min(),j.max()+1
   sub=a[r0:r1,c0:c1];maxi=maximum_filter(sub,size=5)
   cand=(sub>3e-10)&(sub==maxi)&m[r0:r1,c0:c1]
   I,J=np.where(cand);I+=r0;J+=c0;keep=[]
   for start in range(0,len(I),12000):
    u=I[start:start+12000];v=J[start:start+12000]
    b=block(a,u,v).astype(float)*1e9
    bg=np.median(b[:,ring],axis=1)
    noise=1.4826*np.median(np.abs(b[:,ring]-bg[:,None]),axis=1)
    keep.append((b[:,5,5]-bg>=8*noise)&(noise>0))
   ids=np.concatenate(keep)
   groups.append(('peak',I[ids],J[ids]))
   # Sensor matched sea controls and unconditional random centers.
   sel=rng.choice(len(i),size=min(len(i),2000),replace=False)
   groups.append(('plain',i[sel],j[sel]))
   if d==66:
    match=(i%16==9)&(side[i//16]==0)&(np.abs(j-1310)<250)&(dist[i,j]>6)&(dist[i,j]<300)
    pool=np.where(match)[0];sel=rng.choice(pool,size=min(len(pool),16000),replace=False)
    groups.append(('same',i[sel],j[sel]))
   for name,u,v in groups:
    n=len(u);b=block(a,u,v);mask=block(good,u,v)
    ddy,ddx=block(lat,u,v),block(lon,u,v)
    dists=g.inv(lon[u,v].astype(float),lat[u,v].astype(float),np.full(n,x0),np.full(n,y0))[2]/1000
    row=u//16
    meta=np.column_stack((u*0+d,u,v,lat[u,v],lon[u,v],dists,z[u,v],az[u,v],moon[u,v],land[u,v],side[row],sq[row],gq[row],time[row],q[u,v],qg[u,v],mask.sum(axis=(1,2)),mask[:,3:8,3:8].sum(axis=(1,2))))
    where=(slice(None),slice(4,7),slice(4,7))
    tables.append((np.full(n,name),meta,b,np.stack((ddy[where],ddx[where]),axis=1)))
   print(d,'coords',ii,jj,'candidates',len(I),'marked',sum(ids),'extra',len(groups[-1][1]),flush=True)
  del lon,lat,dist,z,az,moon,sea,good,q,qg,a,i,j,land,sub,maxi,m,cand
 out={k:np.concatenate(t)for k,t in zip(('kind','meta','chips','geo'),zip(*tables))}
 np.savez_compressed('chips.npz',**out)
 Path('RAW').write_text('\n'.join(hashes)+'\n')
 print('total',len(out['kind']))
if __name__=='__main__':read(Path(sys.argv[1]))
