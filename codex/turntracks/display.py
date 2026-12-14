from pathlib import Path
import numpy as np
from pyproj import Transformer
import matplotlib.pyplot as plt
d=np.load('field.npz');L,T=d['origin'];z=np.unpackbits(d['mask'],axis=1)
def grid(i,j):return Transformer.from_crs(3857,4326,always_xy=True).transform(L+150*i,T-150*j)
x,y=grid(0,0);a,b=grid(z.shape[1],z.shape[0])
print(x,y,a,b)
fig,ax=plt.subplots(figsize=(12,9))
ax.imshow(z[::7,::7],cmap='gray',origin='upper')
ax.set_xticks(np.arange(0,len(z[0])//7,50));ax.set_yticks(np.arange(0,len(z)//7,50))
ax.grid(alpha=.25)
fig.tight_layout();fig.savefig('../raw/mask.png',dpi=100)
