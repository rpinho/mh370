"""North-up native pixel plots. Neither interpolation nor local contrast stretching."""
from fields import *
os.environ['MPLCONFIGDIR']=str(home/'mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
cm=plt.get_cmap('gray').copy();cm.set_bad('#103650')
def draw(ax,c,cx=0,cy=0,r=300,stretch=(0,255),ring=False):
 z,ok,X,Y=c;dx=X[1]-X[0];dy=Y[0]-Y[1]
 ax.imshow(np.ma.masked_where(~ok,z),cmap=cm,vmin=stretch[0],vmax=stretch[1],interpolation='nearest',extent=(X[0]-dx/2-cx,X[-1]+dx/2-cx,Y[-1]-dy/2-cy,Y[0]+dy/2-cy))
 ax.set_xlim(-r,r);ax.set_ylim(-r,r);ax.set_axis_off()
 if ring:ax.add_patch(Circle((0,0),100,fill=False,ls='--',lw=.8,color='#ffcc64'))
 ax.plot([-r*.87,-r*.87+100],[-r*.87,-r*.87],lw=3,color='#6bf9f7')
def atlas():
 fig,axes=plt.subplots(3,4,figsize=(12,10),dpi=120)
 fig.subplots_adjust(left=.028,right=.972,bottom=.075,top=.90,hspace=.20,wspace=.05)
 for ax,(name,(x,y,a)) in zip(axes.flat,contacts.items()):
  i=target(name)
  c=crop(name,raster(i))
  draw(ax,c,r=400,ring=True)
  ax.set_title(f'{name}   /   {layers[i]}',fontsize=11)
 fig.text(.036,.957,'Phase 2 sonar contacts between 33°S and 36°S',fontsize=19,weight='bold',color='#153b4a')
 fig.text(.036,.93,'Each square spans 800 m, north up. The dashed ring is 100 m from the archived coordinate. Cyan bar, 100 m.',fontsize=12)
 fig.text(.036,.036,'Native 5 m visualization mosaics, full 0–255 display. Blue indicates no positive display value. GA / AusSeabed, 2018, CC BY 4.0.',fontsize=10)
 fig.savefig('atlas.png')
 plt.close(fig)
if __name__=='__main__':atlas()
def paired():
 names=['FE0086','FD0301','FD0289','FE0116','FE0152','FE0150']
 fig,axes=plt.subplots(6,4,figsize=(10.5,16),dpi=115)
 fig.subplots_adjust(left=.10,right=.975,bottom=.05,top=.93,hspace=.04,wspace=.04)
 ras=[raster(i) for i in range(3)]
 for row,name in enumerate(names):
  c=crop(name,ras[1]);ctr=list(centers(name))
  comp={'FE0152':2,'FD0289':0,'FE0116':0}.get(name)
  for col,k in enumerate([2,0,3,0]):
   ax=axes[row,col];_,x,y=ctr[k]
   image=crop(name,ras[comp]) if col==3 and comp is not None else c
   draw(ax,image,x,y,r=150 if col==3 and comp is None else 310,ring=True)
   if col==0:ax.text(-.12,.5,name,rotation=90,transform=ax.transAxes,ha='center',va='center',weight='bold',fontsize=11)
   if col==3:ax.text(.06,.92,layers[comp] if comp is not None else '2× center',transform=ax.transAxes,color='#ffffff',fontsize=9,weight='bold',bbox={'facecolor':'#0f3548','edgecolor':'none','alpha':.8})
   if row==0:ax.set_title(['−600 m','Contact','+600 m','Second view'][col],fontsize=12,weight='bold')
 fig.text(.06,.973,'Deep Tow contacts and controls along the reported heading',fontsize=17,weight='bold',color='#153b4a')
 fig.text(.06,.951,'North up. Each cyan bar spans 100 m. Dashed rings mark the inner 100 m radius.',fontsize=10)
 fig.text(.06,.026,'Native 5 m visualization mosaics, 0–255 display. Blue marks no positive display value. GA / AusSeabed, 2018, CC BY 4.0.',fontsize=9)
 fig.savefig('controls.png');plt.close(fig)
if __name__=='__main__':paired()
