from bank import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.ticker import FuncFormatter
from contextlib import chdir
data=e.read('mapped.csv')
x,y=np.array([[float(r[k]) for r in data]for k in ['lon','lat']])
bounds=x.min()-.13,x.max()+.13,y.min()-.09,y.max()+.09
a,b,c,d=bounds
u,v=np.meshgrid(np.linspace(a,b,1040),np.linspace(c,d,700))
with chdir(base/'southmask'):scan=load()
s=scan(u.ravel(),v.ravel())
fig,ax=plt.subplots(figsize=(10,8.2),dpi=152,facecolor='#fbf9f4')
fig.subplots_adjust(left=.10,right=.95,bottom=.17,top=.83)
ink='#182f41'
ax.pcolormesh(u,v,s['display'].reshape(u.shape),shading='nearest',cmap=ListedColormap(['#f8efdd','#c0dce1']))
ax.contour(u,v,s['atsb'].reshape(u.shape),levels=[.5],colors=['#497880'],linewidths=.95)
ax.set_aspect(1/np.cos(np.radians(38)))
for key,color,label,size in [('11','#285972','Visible sonar',11),('01','#b6691a','Blank within outline',23),('00','#ac3420','Blank beyond outline',23)]:
 hit=np.array([q['display']+q['atsb']==key for q in data])
 ax.scatter(x[hit],y[hit],s=size,c=color,edgecolors='white',linewidths=.35,label=f'{sum(hit)}  {label}')
hit=np.array([q['duration']=='60'for q in data])
ax.scatter(x[hit],y[hit],facecolors='none',edgecolors=ink,linewidths=.9,s=49,label='60 s reference')
ax.xaxis.set_major_formatter(FuncFormatter(lambda a,b:f'{a:g}°E'))
ax.yaxis.set_major_formatter(FuncFormatter(lambda a,b:f'{-a:g}°S'))
ax.tick_params(colors=ink,labelsize=9)
ax.spines[:].set_visible(False)
ax.grid(alpha=.23,color='white')
ax.legend(loc='upper center',bbox_to_anchor=(.5,-.085),frameon=False,ncols=4,fontsize=9,labelcolor=ink,handletextpad=.2,columnspacing=1.2)
fig.text(.077,.943,'MH370    /    SOUTHERN INDIAN OCEAN                                      MODEL SENSITIVITY    •    PRIVATE',size=10,color='#31606b',weight='bold')
fig.text(.075,.889,'How a turn changes the sonar coverage underneath',size=21,weight='bold',color=ink)
fig.text(.077,.85,'Each dot is a simulated endpoint. Only the direction and duration of the bank vary within each of 14 starting states.',size=10,color=ink)
fig.text(.077,.056,'Blue shading shows visible survey imagery. The line follows a reconstruction of the historical search boundary.',size=10,color=ink)
fig.text(.077,.028,'Many points overlap. Blank areas do not establish missed searches. No aircraft contact has been identified.',size=10,color=ink)
fig.savefig('turns.png')
