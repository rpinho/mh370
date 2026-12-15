import numpy as np,csv,os
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from pyproj import Transformer
fig,ax=plt.subplots(1,2,figsize=(12,6.4),gridspec_kw={'width_ratios':[.89,1.4]})
fig.subplots_adjust(left=.075,right=.966,top=.744,bottom=.215,wspace=.32)
ink='#112F44';muted='#486174';green='#08756e';rust='#ae461e';yellow='#f8b939'
fig.text(.039,.914,'What can the reported light near Sumatra tell us?',weight='bold',size=20,color=ink)
fig.text(.039,.851,'7 March 2014   /   18:55:37 UTC      •      The light’s identity is unknown. Aircraft positions depend on altitude.',size=12,color=muted)
for a in ax:
 a.set_axisbelow(True);a.grid(axis='y',color='#dfe6e9',lw=.7)
 a.spines[:].set_visible(False);a.tick_params(length=0,pad=5,colors=muted,labelsize=9)
a=ax[0]
a.set_title('Before using the light',loc='left',fontsize=14,weight='bold',pad=12,color=ink)
r=list(csv.DictReader(open(Path(os.environ.get('MH_ROOT','..'))/'sumatra/light.csv')))
tr=Transformer.from_crs(4326,'+proj=aeqd +lat_0=5.355020311208546 +lon_0=94.20606158496355 +datum=WGS84 +units=km',always_xy=True)
for key,c in [('joint',green),('timings',rust),('bend_speed','#5f73a7')]:
 x,y=tr.transform(*zip(*[(float(i['lon']),float(i['lat']))for i in r if i['mode']==key]))
 a.scatter(x,y,s=16,alpha=.78,edgecolors='none',color=c)
a.scatter([0],[0],s=198,marker='*',facecolor=yellow,edgecolor=ink,zorder=5)
a.annotate('Estimated position\nat 10,700 m',(0,0),(-35,14),arrowprops=dict(arrowstyle='-',color=ink,shrinkB=10),color=ink,size=9)
a.text(-35,-17,'Joint fit',color=green,weight='bold');a.text(-35,-36,'Least squares',color='#5f73a7',weight='bold');a.text(-35,-60,'Timing only¹',color=rust,weight='bold')
a.set(xlim=(-39,56),ylim=(-67,24),xlabel='Eastward offset (km)',ylabel='Northward offset (km)')
a.set_aspect('equal',adjustable='box');a.xaxis.set_major_locator(MultipleLocator(20))
a=ax[1];a.set_title('After requiring routes to pass through it',loc='left',fontsize=14,weight='bold',pad=12,color=ink)
rows=list(csv.DictReader(open('epochs.csv')))
for j,b in enumerate(range(4500,9901,900)):
 y=np.array([float(r['tmax'])for r in rows if int(r['bend'])==b])
 x=np.array([float(r['site']) for r in rows if int(r['bend'])==b])/210+j
 a.scatter(x,y,s=11,alpha=.64,edgecolors='none',color=green)
 a.plot([j-.2,j+.2],[np.median(y)]*2,color=ink,lw=2)
a.axhline(29,ls=(0,(4,3)),color=rust);a.text(-.38,19,'29 μs reference standard deviation',color=rust,fontsize=10)
a.annotate('All 51 routes fall\nwithin 30.8–32.7 μs',(5,34),(3.73,83),color=ink,fontsize=11,arrowprops=dict(arrowstyle='->',color=ink,shrinkB=4))
a.set_xticks(range(7),['20:15','20:30','20:45','21:00','21:15','21:30','21:45'])
a.set(xlim=(-.5,6.5),ylim=(0,107),ylabel='Largest hourly timing miss (μs)',xlabel='Assumed time of later course change (UTC)')
for a in ax:
 a.xaxis.label.set_color(muted);a.yaxis.label.set_color(muted)
fig.text(.045,.077,'¹ Timing only minimizes the largest hourly error. Each group on the right contains 17 endpoints in three weather fields.',size=10,color=muted)
fig.text(.045,.037,'Dots show fitted scenarios. Horizontal bars mark medians. No independent observation establishes a course change at any of these times.',size=10,color=muted)
fig.savefig('comparison.png',dpi=160)
