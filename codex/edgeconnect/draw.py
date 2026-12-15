from check import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt,colors
from matplotlib.lines import Line2D
fig=plt.figure(figsize=(12,7),facecolor='#f8f7f2')
navy='#123144';water='#fbfaf5';teal='#4e8891';ochre='#d8531b';gray='#45606a'
def text(x,y,txt,sz,style='normal',color=navy):fig.text(x,y,txt,fontsize=sz,color=color,fontweight=style)
text(.055,.929,'MH370    /    SOUTHERN INDIAN OCEAN                                      SURVEY COVERAGE    •    13 DEC 2026',10,'bold',teal)
text(.055,.851,'The blank area connects to the edge of both maps',24,'bold')
text(.055,.798,'Twelve simulated endpoints land in one narrow opening between mapped strips.',14)
z=np.load('global5.npz');mask=np.unpackbits(z['ok'],count=int(z['cols']),axis=-1)
walk=np.loadtxt('walk.csv',delimiter=',',skiprows=1)
x,y,s,m,p=load('depth');X,Y=Transformer.from_crs(4326,3857,always_xy=True).transform(*p.T)
x0,y0=X.mean(),Y.mean()
k=np.cos(np.radians(p[:,1].mean()))/1000
def rel(x,y):return (x-x0)*k,(y-y0)*k
def panel(pos,n):
 a=fig.add_axes(pos,facecolor=water)
 for t in a.spines.values():t.set_color('#c9d6d4')
 a.tick_params(length=0,pad=6,labelsize=9,colors=gray)
 a.set_title(n,loc='left',fontsize=12,color=navy,fontweight='bold',pad=10)
 a.set_aspect('equal')
 return a
def layer(a,u,v,s,m):
 X,Y=rel(u,v);a.imshow(m,extent=(X,X+s*k*m.shape[1],Y-s*k*m.shape[0],Y),interpolation='nearest',cmap=colors.ListedColormap([water,teal]))
def route(a):
 u,v=rel(float(z['X'])+(walk[:,0]+.5)*750,float(z['Y'])-(walk[:,1]+.5)*750)
 a.plot(u,v,lw=1.6,color=navy)
 a.scatter(*rel(X,Y),s=26,c=ochre,edgecolors='white',linewidths=.65,zorder=4)
a=panel([.05,.235,.44,.475],'01    Full-grid connectivity test')
layer(a,float(z['X'])+750*1080,float(z['Y'])-750*4210,750,mask[4210:4630,1080:1580]);route(a)
a.set(xlim=(-100,114),ylim=(-28,182),xticks=[-100,-50,0,50,100],yticks=[0,50,100,150])
a.annotate('Continues west',xy=(-97,148),xytext=(-88,161),color=navy,fontsize=9,arrowprops=dict(arrowstyle='->',color=navy))
a.add_patch(plt.Rectangle((-26,-25),52,52,fill=False,edgecolor=navy,ls='--',lw=1))
a.set_ylabel('North of group center (km)',fontsize=9,color=gray)
a=panel([.49,.235,.44,.475],'02    At the edge of the depth map')
layer(a,x,y,s,m);route(a);a.set(xlim=(-26,26),ylim=(-25,27),xticks=[-20,-10,0,10,20],yticks=[-20,-10,0,10,20])
for a in fig.axes:a.set_xlabel('East of group center (km)',fontsize=9,color=gray)
fig.legend([Line2D([0],[0],marker='s',ls='',color=teal),Line2D([0],[0],color=navy),Line2D([0],[0],marker='o',ls='',color=ochre)],['Phase 1 mapping','Connected blank cells','Modeled endpoints'],loc='lower center',bbox_to_anchor=(.5,.09),ncol=3,fontsize=11,frameon=False,labelcolor=navy)
text(.055,.059,'The line follows blank cells in both Phase 1 products. It tests connectivity and carries no information about aircraft or ship motion.',10)
text(.055,.029,'Geoscience Australia and partners, CC BY 4.0    /    Approximate local distances    /    No aircraft contact identified',9,color=gray)
fig.savefig('opening.png',dpi=145)
