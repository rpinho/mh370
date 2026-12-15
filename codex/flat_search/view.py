from challenge import *
os.environ['MPLCONFIGDIR']=str(home/'mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
cm=plt.get_cmap('gray').copy();cm.set_bad('#132f48')
def plot(ax,z,x,y,span,peaks=None,seaminfo=None):
 dx=x[1]-x[0];dy=y[0]-y[1]
 ax.imshow(np.ma.masked_where(z<=0,z),origin='upper',interpolation='nearest',extent=[x[0]-dx/2,x[-1]+dx/2,y[-1]-dy/2,y[0]+dy/2],cmap=cm,vmin=0,vmax=255)
 if peaks is not None and len(peaks):ax.scatter(*peaks.T,s=55,facecolors='none',edgecolors='#05bedf',lw=1.1)
 if seaminfo is not None:
  a,q=seaminfo;t=np.deg2rad(a)
  u=np.arange(-260,261)
  ax.plot(u*np.sin(t)+q*np.cos(t),u*np.cos(t)-q*np.sin(t),color='#b86bff',lw=1,ls='--')
 ax.add_patch(Circle((0,0),100,edgecolor='#ffad1d',fill=False,ls='--',lw=1.1))
 ax.plot([-span*.85,-span*.85+100],[-span*.85,-span*.85],lw=3,color='#0bf6eb')
 ax.set_xlim(-span,span);ax.set_ylim(-span,span);ax.set_axis_off()
def get(row,t=5):
 b,i,j=map(int,(row['block'],row['row'],row['col']))
 x,y=float(row['lon']),float(row['lat'])
 z,X,Y,p,f,a,q=set0(b,i,j,t)
 w,u,v,c,d,r=set1(x,y)
 return (z,X,Y,p[f],(a,q)),(w,u,v,r,None)
def strongest():
 row=read('challenge5')[0]
 fig,axes=plt.subplots(2,2,figsize=(9.7,10.9),dpi=120)
 fig.subplots_adjust(left=.03,right=.97,top=.875,bottom=.083,hspace=.04,wspace=.035)
 for i,(z,x,y,p,s) in enumerate(get(row)):
  plot(axes[0,i],z,x,y,380)
  plot(axes[1,i],z,x,y,150,p,s)
  axes[0,i].set_title(['Deep Tow','AUV'][i],fontsize=13,weight='bold')
 fig.text(.038,.951,'How two sonar artifacts can look like a match',fontsize=19,weight='bold',color='#17394d')
 fig.text(.038,.921,'35.08846°S, 92.77114°E. The striped patch crosses the edge in the AUV display.',fontsize=11)
 fig.text(.038,.05,'Orange ring, 100 m radius. Cyan bars, 100 m. Blue circles, selected peaks. Violet line, fitted edge.',fontsize=10)
 fig.text(.038,.026,'North up. Native 5 m displays. Geoscience Australia / AusSeabed, 2018, CC BY 4.0.',fontsize=10)
 fig.savefig('strongest.png');plt.close(fig)
if __name__=='__main__':strongest()
def atlas(t=5):
 rows=read('challenge'+str(t));cols=4;N=(len(rows)+cols-1)//cols
 fig,axes=plt.subplots(2*N,cols,figsize=(10.8,5.65*N+1.05),dpi=100)
 fig.subplots_adjust(left=.024,right=.976,top=1-.92/(5.65*N+1.05),bottom=.33/(5.65*N+1.05),hspace=.17,wspace=.035)
 for j,row in enumerate(rows):
  for k,(z,x,y,p,s) in enumerate(get(row,t)):
   ax=axes[2*(j//4)+k,j%4]
   plot(ax,z,x,y,285,p,s)
   ax.set_title(f"{j+1}   {'DT' if k==0 else 'AUV'}    "+(f"{abs(float(row['lat'])):.4f}°S {float(row['lon']):.4f}°E" if k==0 else f"15 m matches   {row['match15'] or '—'}"),fontsize=9)
 for j in range(len(rows),4*N):
  for k in range(2):axes[2*(j//4)+k,j%4].set_axis_off()
 fig.text(.03,1-.29/(5.65*N+1.05),f"Deep Tow and AUV displays at all {len(rows)} fields passing the {t}-unit screen",fontsize=16,weight='bold',color='#17394d')
 fig.text(.03,1-.53/(5.65*N+1.05),'North up. Orange ring and cyan bar, 100 m. Violet line, fitted edge. Blue background, no positive display.',fontsize=10)
 fig.text(.03,.10/(5.65*N+1.05),'Geoscience Australia / AusSeabed, 2018, CC BY 4.0. Deep Tow dark patches shown after edge removal. AUV patches shown before removal.',fontsize=9)
 fig.savefig(f'atlas{t}.png');plt.close(fig)
if __name__=='__main__':atlas(5);atlas(4)
