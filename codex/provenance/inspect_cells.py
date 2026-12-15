import numpy as np, json
from scipy import ndimage as nd
from pathlib import Path
loc=dict(A=(92.69278,-34.81045),B=(92.70389,-34.81773),C=(92.62271,-34.78569),W=(91.24056,-35.69682),SE=(92.435,-35.87045))
d=np.load('T26.npz')
lon,lat=d['lon'],d['lat']
X,Y=np.meshgrid(lon,lat)
G,T,S,O,B=[np.load(k+'.npz')['z'] for k in ('G26','T26','S27','S24','B27')]
def dist(k):
 x,y=loc[k];return np.hypot((X-x)*111.32*np.cos(np.deg2rad(y)),(Y-y)*110.94)
if __name__=='__main__':
 add=(T==11)&(S==0)
 labs,n=nd.label(add);ids=np.argsort(np.bincount(labs.flat))[::-1][1:17]
 for i in ids:
  m=labs==i
  print(i,m.sum(),[round(float(j),3) for j in (X[m].min(),X[m].max(),Y[m].min(),Y[m].max())])
 for k in loc:
  r=dist(k)
  mask=r<3
  q=np.unravel_index(r.argmin(),r.shape)
  print(k,lon[q[1]],lat[q[0]],G[q],T[q],S[q],B[q],np.unique(T[mask],return_counts=True),np.percentile(abs(G[mask]-B[mask]),[10,50,90]),r[add].min())
