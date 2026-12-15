from compare import *
import os
os.environ.setdefault('MPLCONFIGDIR',str(Path('mpl').resolve()))
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
from matplotlib.ticker import FuncFormatter
m=next(g for n,g in shp('posterior_runs') if n=='core')
oi=s.union_all([g for k,g in shp('oi_coverage') if k=='oi2018' or k.startswith('oi2025p')])
lon=np.arange(90.92,93.04,.001);lat=np.arange(-36.42,-35.39,.001)
x,y=np.meshgrid(lon,lat)
survey=np.logical_or.reduce([valid(Raster(i,3).sample(x,y),i) for i in range(4)])
cover=s.contains_xy(oi,x,y)
core=s.contains_xy(m,x,y)
z=np.where(survey,1,np.where(cover,2,np.where(core,3,0)))
colors=['#f7f8f6','#235676','#8ec4bd','#ffcf60']
fig=plt.figure(figsize=(13,8),dpi=135,facecolor='white')
ax=fig.add_axes([.07,.165,.9,.68])
ax.imshow(z,origin='lower',extent=(lon.min(),lon.max(),lat.min(),lat.max()),cmap=ListedColormap(colors),aspect=1.23,interpolation='nearest')
ax.xaxis.set_major_formatter(FuncFormatter(lambda n,p:f'{n:g}°E'))
ax.yaxis.set_major_formatter(FuncFormatter(lambda n,p:f'{abs(n):g}°S'))
ax.tick_params(length=0,pad=6,labelsize=9)
for sp in ax.spines.values():sp.set_visible(False)
for l in [.25,.435]:
 if l==.25: u,v,label,dx,dy=91.24056,-35.69682,'W    6.7 km',-.18,.14
 else:u,v,label,dx,dy=92.435,-35.87045,'SE    5.7 km',.08,-.16
 ax.scatter(u,v,s=55,color='#63201e',edgecolor='white',zorder=6)
 ax.annotate(label,(u,v),(u+dx,v+dy),fontsize=11,weight='bold',bbox=dict(boxstyle='round,pad=0.4',fc='white',ec='#63201e'),arrowprops=dict(arrowstyle='-',color='#63201e',lw=1.4))
ax.plot([91.03,91.252],[-36.32,-36.32],lw=3,color='#19262d')
ax.text(91.14,-36.36,'20 km',fontsize=9,ha='center')
fig.text(.07,.935,'MH370  /  Where the public sonar maps leave gaps',fontsize=20,weight='bold',color='#172936')
fig.text(.07,.891,'Labels give distance to the nearest mapped footprint. W leads on the base map. SE holds up if the later search extended 10 km farther.',fontsize=10.2)
fig.legend(handles=[Patch(fc=c,label=l) for c,l in zip(colors[1:],['Australian-led sonar imagery','Inferred Ocean Infinity coverage','Model core outside both'])],loc='lower center',bbox_to_anchor=(.5,.068),ncols=3,frameon=False)
fig.text(.07,.045,'Coverage only. The gaps do not establish that the seabed is unsearched or that wreckage is present.',fontsize=9.7,weight='bold')
fig.text(.07,.021,'Source: Governments of Australia, Malaysia and the People’s Republic of China, 2018. MH370 Phase 2 data (CC BY 4.0). Later coverage and core: CAPTION / arniXIII v1.2.',fontsize=8.2)
fig.savefig('coverage.png')
