import numpy as np,csv
from numpy.polynomial.legendre import leggauss
from pathlib import Path
import zipfile
with zipfile.ZipFile('../../markradio15/src/boeing.zip') as z: q=np.loadtxt(z.open('Case 04.csv'),delimiter=',',skiprows=1)[:,3]
for r in csv.DictReader(open('fits.csv')):
 if r['n']!='32' or r['status']!='witness':continue
 a=Path(r['mode']+'_'+r['width']+'_'+r['cap']+'.csv')
 t,h,v,acc,j=np.loadtxt(a,delimiter=',',skiprows=1).T
 nodes,w=leggauss(3);s=(nodes+1)/2
 x=t[:-1,None]+np.diff(t)[:,None]*s
 z=(j[:-1,None]*(1-s)+j[1:,None]*s)*w*np.diff(t)[:,None]/2
 err=[]
 for i,time in enumerate(t):
  dt=time-t[0]
  u=time-x[:i]
  out=[h[0]+dt*v[0]+dt*dt*acc[0]/2+np.sum(z[:i]*u**2)/2,v[0]+dt*acc[0]+np.sum(z[:i]*u),acc[0]+np.sum(z[:i])]
  err.append(np.abs(np.array(out)-[h[i],v[i],acc[i]]))
 assert np.max(err)<1e-5
 idx=np.searchsorted(t,np.arange(298,318))
 assert np.max(abs(h[idx]/.3048-q[298:318]))<float(r['width'])+1e-5
 assert np.max(abs(j))<float(r['peak'])+1e-5
 print(a.name,'max convolution error',round(np.max(err),10))
