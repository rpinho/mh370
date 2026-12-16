"""Separate implementation of 5 Hz Study 02 propagation. Two source columns in a single solve.
Uses the same imported profiles and starter, explicitly shared uniform range stepping, no terrain-specific step rule."""
from experiment import *
from scipy.fft import dst
def pathloss(t,s,zs,cap,flat):
 z=t['z_grid'][1:-1];dz=z[1]-z[0];depth=t['depth_m'];r=1000*t['r_km'];c=t['c_zr'][1:-1]
 freq=5.;v0=1490.;k=2*np.pi*freq/v0
 prop=1j*(np.sqrt((k*k-(np.arange(1,len(z)+1)*np.pi/8000)**2).astype(complex))-k)
 psi=np.stack([a._greene_starter(z,source,k)for source in zs]).astype(complex)
 rec=abs(z-s['z_r'])<=50
 damp=.004*np.maximum((z-6500.)/1500.,0)**3
 vals=[];ops={}
 for i,L in enumerate(np.diff(r)):
  h0,h1=(5000.,5000.)if flat else depth[i:i+2]
  steps=math.ceil(L/cap)
  step=L/steps
  if steps not in ops:
   ops[steps]=np.exp(prop*step)
  diff=ops[steps]
  wet=np.exp(.5*step*(1j*k*(2*v0/(c[:,i]+c[:,i+1])-1)-damp))
  beds={};prev=-1
  for j in range(steps):
   h=h0+(j+.5)*(h1-h0)/steps
   b=2800. if h<=3500 else 1800.
   cut=z.searchsorted(h,side='right')
   if (b,cut)!=prev:
    if b not in beds:beds[b]=np.exp(.5*step*(1j*k*(v0/b-1)-damp-.5/8.6858896*freq/b))
    ray=wet.copy();ray[cut:]=beds[b][cut:];prev=b,cut
   psi*=ray
   w=dst(psi,type=1,norm='ortho',overwrite_x=True)
   w*=diff
   psi=dst(w,type=1,norm='ortho',overwrite_x=True)
   psi*=ray
  if r[i+1]>=r[-1]-50000:vals.append((abs(psi[:,rec])**2).mean(1)/r[i+1])
 return -10*np.log10(np.mean(vals,axis=0))
def pair(task):
 idx,station,n,cap=task
 p=points[idx];s=a.STATIONS[station]
 tr=ocean().extract_transect(*a.seventh_arc_point(p['arc_lat'],p['offset_nm']),s['lat'],s['lon'],dr_km=2,z_grid=np.linspace(0.,8000.,n+1))
 src=ocean().extract_transect(*a.seventh_arc_point(p['arc_lat'],p['offset_nm']),s['lat'],s['lon'],dr_km=2,z_grid=np.linspace(0.,8000.,257))
 zs=[min(src['z_sofar_r'][0],src['depth_m'][0]-200.),10.]
 real,flat=[pathloss(tr,s,zs,cap,f)for f in (False,True)]
 return [dict(point=p['id'],station=station,source=y,depth=zs[i],cap=cap,n=n,dr=2.,real=real[i],flat=flat[i],loss=real[i]-flat[i],reported=p['stations'][station][y]['delta_tl_dB']) for i,y in enumerate(['sofar_clamp200m','surface_10m'])]
if __name__=='__main__':
 cases=[(i,s,n,cap)for n,cap in [(256,250),(256,125),(256,62.5),(512,125),(512,62.5),(256,31.25),(512,31.25),(1024,125),(1024,62.5),(1024,31.25),(512,15.625)]for i,s in [(7,'HA08s'),(0,'HA01'),(0,'HA08s')]]
 cases.extend((i,s,256,c) for c in (62.5,31.25) for i in range(9) for s in a.STATIONS if (i,s,256,c) not in cases)
 with Pool(int(os.getenv('NPROC','4')))as pool,open('paired.csv','w')as f:
  for i,rows in enumerate(pool.imap(pair,cases)):
   if i==0:w=csv.DictWriter(f,list(rows[0]));w.writeheader()
   w.writerows(rows);f.flush();print(cases[i],[round(q['loss'],3)for q in rows],flush=True)
