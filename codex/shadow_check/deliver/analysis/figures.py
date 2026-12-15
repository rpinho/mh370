from shadow import *
os.environ['MPLCONFIGDIR']=str(Path('mpl').resolve())
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
def panel(ax,f,R=140,annotate=True):
 dx,dy=f.px
 ax.imshow(np.where(f.good,f.v,np.nan),origin='upper',cmap='gray',vmin=-4,vmax=4,interpolation='nearest',extent=(f.X[0]-dx*.5,f.X[-1]+dx*.5,f.Y[-1]-dy*.5,f.Y[0]+dy*.5))
 if annotate:
  ax.add_patch(plt.Circle((0,0),100,fill=False,lw=.8,color='#6edcff',alpha=.8))
  ax.scatter(0,0,s=100,marker='+',color='#6edcff')
 ax.set_xticks([-100,0,100]);ax.set_yticks([-100,0,100]);ax.set_aspect('equal')
 ax.set_xlim(-R,R);ax.set_ylim(-R,R);ax.tick_params(length=2,labelsize=8)
 ax.set_facecolor('#9eb2ba')
def main():
 fig,axes=plt.subplots(2,3,figsize=(12,8.7),layout='constrained')
 for ax,tag,title in zip(axes.ravel(),['DT_FE0086','DT_FE0152','DT_FE0150','Web_FE0086','Web_FE0152','Web_FE0150'],['FE0086   ·   Deep Tow','Wreck 4   ·   Deep Tow','FE0150 geology   ·   Deep Tow','FE0086   ·   GA map','Wreck 4   ·   GA map','FE0150 geology   ·   GA map']):
  f=Field(tag);panel(ax,f);ax.set_title(title,loc='left',fontsize=12,weight='bold')
  if 'FE0152' in tag:
   ax.add_patch(plt.Circle((79,65.7),24,fill=False,color='#ffb743',ls='--',lw=1.25))
  if 'FE0086' in tag:
   for i,p in enumerate(Group(Field('DT_FE0086')).dark):
    x,y=p.peak
    ax.add_patch(plt.Circle((x,y),12,fill=False,color='#ffb743',lw=1.25))
    ax.text(x+12,y+10,str(i+1),color='#ffb743',ha='left',va='bottom',fontsize=11,weight='bold',bbox=dict(facecolor='#00000070',edgecolor='none',pad=0.5))
   if tag.startswith('DT'):
    t=np.arange(-230.,231.)
    l=t[:,None]*unit(49)-27*unit(139)
    ax.plot(l[:,0],l[:,1],ls='--',lw=1.1,c='#65ecba')
    x,y=unit(f.h+90)*48
    ax.annotate('',xy=(-85+x,-70+y),xytext=(-85-x,-70-y),arrowprops=dict(arrowstyle='<->',lw=1.5,color='#ffb743'))
 for ax in axes[:,0]:ax.set_ylabel('North of contact (m)')
 for ax in axes[1]:ax.set_xlabel('East of contact (m)')
 fig.suptitle('Opposite contrast in two displays of the same seabed',fontsize=18,weight='bold')
 fig.savefig('compare.png',dpi=160);plt.close(fig)
 fig,axes=plt.subplots(2,3,figsize=(11.5,8),layout='constrained')
 for ax,tag,title in zip(axes.ravel(),['Web_FE0133','Web_HH0023','Web_FD0309','Web_FE0005','Web_FE0090','Web_FS0056'],['Wreck 3   ·   clipped','HH0023   ·   reported shadows','FD0309   ·   clipped','Drum   ·   clipped','Cable','FS0056   ·   geology']):
  f=Field(tag);panel(ax,f,115)
  ax.set_title(title,loc='left',fontsize=11,weight='bold')
  g=Group(f)
  for a in [f.h+90,f.h-90]:
   for i,j in g.pairs(a):
    ax.annotate('',xy=g.dark[i].center,xytext=g.bright[j].center,arrowprops=dict(color='#ffb743',arrowstyle='->',shrinkA=0,shrinkB=0,lw=1.6))
 for ax in axes[:,0]:ax.set_ylabel('North of contact (m)')
 for ax in axes[1]:ax.set_xlabel('East of contact (m)')
 fig.suptitle('Map controls and the limits of the cached images',fontsize=17,weight='bold')
 fig.savefig('references.png',dpi=140);plt.close(fig)
if __name__=='__main__':main()
