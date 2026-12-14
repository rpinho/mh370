import numpy as np
from pathlib import Path
src=Path('../../southmask/src/display.npz')
z=np.load(src)
out={}
for k in [0,1]:
 L,T,dx,dy,w,h=z[f'ref{k}']
 x0=int((87-L)/dx);x1=int((89.7-L)/dx)
 y0=int((T+36.2)/dy);y1=int((T+38.4)/dy)
 im=np.unpackbits(z[f'mask{k}'][y0:y1],axis=1)[:,x0:x1]
 out[f'ref{k}']=[L+x0*dx,T-y0*dy,dx,dy,x1-x0,y1-y0]
 out[f'mask{k}']=np.packbits(im,axis=1)
np.savez_compressed('checkmask.npz',**out)
