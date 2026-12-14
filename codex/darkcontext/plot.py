import numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from pyproj import Geod
a=np.load('context.npz');z=a['pixels'];x,y=a['xy'];L,T,dx,dy=a['ref']
X=L+(x+.5)*dx;Y=T-(y+.5)*dy
d=Geod(ellps='WGS84').inv(X,Y,X+dx,Y)[2]
fig=plt.figure(figsize=(12,7),dpi=130,facecolor='#f8f7f2')
fig.text(.043,.92,'The dark patch continues beyond the original window',fontsize=21,weight='bold',color='#172329')
fig.text(.045,.87,'Deep Tow backscatter    /    5 m visualization    /    Modeled location 10    /    North up',fontsize=12,color='#42555b')
for i,(x0,x1,y0,y1,label,scale) in enumerate([(269.5,370.5,269.5,370.5,'Original 101 × 101 pixels',100),(205,525,210,530,'Wider view at the same brightness scale',250)]):
 ax=fig.add_axes([.045+i*.486,.155,.423,.627])
 ax.imshow(z,cmap='gray',interpolation='nearest',vmin=0,vmax=255)
 ax.set_aspect(Geod(ellps='WGS84').inv(X,Y,X,Y+dy)[2]/d)
 ax.set(xlim=(x0,x1),ylim=(y1,y0))
 ax.set_title(label,fontsize=12,loc='left',pad=9,color='#172329')
 if i:ax.add_patch(Rectangle((269.5,269.5),101,101,lw=1.4,edgecolor='#006657',facecolor='none'))
 ax.plot(320,320,'+',ms=13,color='#a32600',mew=2)
 xx=x1-(x1-x0)*.06; yy=y1-(y1-y0)*.075
 ax.plot([xx-scale/d,xx],[yy,yy],color='#0d1d24',lw=3)
 ax.text(xx-scale/d/2,yy-.025*(y1-y0),str(scale)+' m',ha='center',va='bottom',fontsize=10,bbox=dict(facecolor='white',alpha=.92,edgecolor='none',pad=1))
 ax.axis('off')
fig.text(.045,.096,'The cross marks a simulated water contact. The dark pixels do not identify an object.',fontsize=11,color='#172329')
fig.text(.045,.049,'Geoscience Australia, MH370 Phase 2 imagery (2018)    /    CC BY 4.0    /    Derived windows',fontsize=9,color='#42555b')
fig.savefig('context.png')
