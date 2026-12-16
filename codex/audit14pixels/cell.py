import numpy as np
with np.load('grid34.npz') as g,np.load('sample34.npz')as s:
 i,j=np.where(g['keep']);use=g['ix']==36*16+10
 r=i[use];c=j[use]
 v=g['v'][use]|g['alpha'][use]
 assert not g['v'][use].any()and not g['o'][use].any()
 m=s['flags'].reshape(*[len(g['y']),7,len(g['x']),7]).transpose(0,2,1,3)[r,c]
 np.savez_compressed('cell.npz',lat=g['y'][r],lon=g['x'][c],source=v,native=(m>0).sum((1,2)),dx=np.diff(g['x'])[0],dy=np.diff(g['y'])[0])
