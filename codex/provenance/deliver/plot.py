from audit import *
import os
os.environ.setdefault('MPLCONFIGDIR',str(Path('mpl').resolve()))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
ink='#122f48'; sub='#546d7e'; oil='#744691'; dark='#d74818'; man='#134958'
inv=np.load('register.npz')['20200002S']
fig=plt.figure(figsize=(13,6.6),facecolor='white')
fig.text(.06,.91,'The new multibeam labels appear away from all five samples',size=20,weight='bold',color=ink)
fig.text(.06,.856,'GEBCO 2019 to 2026   /   Cells marked as multibeam in both editions can still contain newer surveys.',size=12,color=sub)
for i in range(2):
 ax=fig.add_axes([.063+.503*i,.20,.398,.58])
 z=np.where(inherited,1,0)
 z[changed]=2
 ax.imshow(z,origin='lower',extent=[90.75,93.25,-36.25,-34.45],cmap=ListedColormap(['#f0f4f4','#b4d4d3',dark]),interpolation='nearest',aspect=1.22)
 ax.contour(X,Y,oi,levels=[.5],colors=[oil],linewidths=1.5)
 ax.contour(X,Y,inv,levels=[.5],colors=[man],linewidths=1.15)
 if i==0:
  for k,(x,y) in loc.items():
   ax.scatter(x,y,s=25,edgecolor='white',color=ink,zorder=6)
   if k in ('B','C'):continue
   ax.annotate('A, B, C' if k=='A' else k,(x,y),xytext=(4,5),textcoords='offset points',color=ink,weight='bold')
  ax.set(xticks=[91,91.5,92,92.5,93],yticks=[-36,-35.5,-35,-34.5])
  ax.set_title('Study area',loc='left',color=ink,weight='bold',size=11)
  ax.plot([92.75,93.24,93.24,92.75,92.75],[-36.24,-36.24,-35.94,-35.94,-36.24],ls='--',lw=1.1,c=ink)
 else:
  ax.set(xlim=[92.75,93.25],ylim=[-36.25,-35.94],xticks=[92.8,92.9,93,93.1,93.2],yticks=[-36.2,-36.1,-36,-35.95])
  ax.set_title('Southeast corner    /    2020 transit footprint',loc='left',color=ink,weight='bold',size=11)
 ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:g}°E'))
 ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{-x:g}°S'))
 ax.tick_params(colors=sub,size=2,labelsize=9)
 for sp in ax.spines.values():sp.set_color('#93aab5')
fig.legend(handles=[Line2D([0],[0],color=c,lw=w,label=x) for c,w,x in [('#b4d4d3',7,'Multibeam in both editions'),(dark,7,'New multibeam label'),(oil,2,'2018 Site 1 estimate'),(man,2,'RV Investigator footprint')]],loc='center',bbox_to_anchor=(.5,.106),frameon=False,ncol=4,fontsize=10,labelcolor=ink)
fig.text(.06,.026,'GEBCO Compilation Group  •  Australian Marine Data Register  •  Site 1 traced by Frederik Lilani  •  Footprints indicate extent, not detection quality.',size=9,color=sub)
fig.savefig('changes.png',dpi=158)
