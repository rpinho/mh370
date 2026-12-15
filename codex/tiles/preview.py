import numpy as np, json
import matplotlib.pyplot as plt
f=np.load('FE0196_0.npz')
x,y,z=f['x'],f['y'],f['z']
X,Y=json.load(open('p2.geojson'))['features'][-1]['geometry']['coordinates']
r=np.argmin(abs(y-Y));c=np.argmin(abs(x-X))
print('row, col',r,c,z[r,c],np.sum(z>0));print(z[r-4:r+5,c-4:c+5])
fig,axes=plt.subplots(1,3,figsize=(13,4.3))
for ax,n in zip(axes,[400,85,18]):
 ax.imshow(z,cmap='gray',interpolation='nearest')
 ax.set(xlim=(c-n,c+n),ylim=(r+n,r-n))
 ax.add_patch(plt.Circle((c,r),n/5,fill=False,color='#ff8d33',lw=.7))
fig.tight_layout();fig.savefig('test.png')
