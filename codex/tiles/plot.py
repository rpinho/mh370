from compare import *
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
plt.rcParams.update({'font.size':10,'text.color':'#162F40','axes.labelcolor':'#162F40','xtick.color':'#465969','ytick.color':'#465969'})
fig=plt.figure(figsize=(12.4,7.5))
fig.text(.055,.93,'What does the sonar show at FE0196?',fontsize=19,weight='bold')
fig.text(.055,.883,'Fugro AUV   /   January 2017   /   Five-metre visualization grid   /   North up',fontsize=12,color='#455E6D')
x,y,z=data('FE0196',0)
dx=x[1]-x[0];dy=y[0]-y[1]
cm=plt.get_cmap('gray').copy();cm.set_bad('#0b3145')
for j,(title,w) in enumerate([('Survey strip',950),('Catalog position',190),('Native grid',75)]):
 ax=fig.add_axes([.055+j*.319,.376,.275,.446])
 ax.imshow(np.ma.masked_equal(z,0),extent=[x[0]-dx/2,x[-1]+dx/2,y[-1]-dy/2,y[0]+dy/2],interpolation='nearest',cmap=cm,vmin=0,vmax=255)
 ax.set(xlim=(-w,w),ylim=(-w,w))
 ax.set_xticks([]);ax.set_yticks([])
 ax.spines[:].set_visible(False)
 ax.set_title(title,loc='left',fontweight='bold',fontsize=12,pad=8)
 ax.add_patch(Circle((0,0),[100,75,35][j],fill=False,color='#f5791b',lw=1.45))
 length=[500,100,25][j]
 ax.plot([-.87*w,-.87*w+length],[-.83*w]*2,color='black',lw=4)
 ax.plot([-.87*w,-.87*w+length],[-.83*w]*2,color='white',lw=2)
 ax.text(-.875*w,-.72*w,str(length)+' m',fontsize=9,bbox={'pad':2,'fc':'white','ec':'none','alpha':.91})
fig.text(.055,.333,'Orange circles mark 100, 75 and 35 m radii. Navy marks missing image data. The same gray scale applies to all three panels.',fontsize=10)
rows=list(csv.DictReader(open('windows.csv')))
for j,(key,title) in enumerate([('std','Intensity variation'),('abs_contrast','Contrast with surroundings'),('axis_ratio','Dark pixel elongation')]):
 ax=fig.add_axes([.057+.319*j,.103,.27,.156])
 for i,r in enumerate([75,35]):
  controls=[float(k[key]) for k in rows if int(k['radius'])==r and k['across']=='0' and abs(int(k['along']))>=50]
  center=next(float(k[key]) for k in rows if int(k['radius'])==r and k['across']=='0' and k['along']=='0')
  ax.scatter(controls,np.arange(len(controls))%3*.115+i-.115,s=23,color='#437488',alpha=.77,edgecolor='none')
  ax.scatter(center,i,marker='D',s=58,color='#f5791b',zorder=3,edgecolor='#fff')
 ax.set_title(title,fontweight='bold',fontsize=11,loc='left',pad=3)
 ax.set_yticks([0,1],['75 m','35 m']);ax.set_ylim(-.45,1.5);ax.tick_params(length=0,pad=4)
 ax.grid(axis='x',lw=.6,color='#dae3e5');ax.set_axisbelow(True);ax.spines[:].set_visible(False)
fig.text(.055,.032,'Orange diamonds show FE0196. Blue dots show nearby windows along the survey heading. Neighboring windows can overlap.',fontsize=10)
fig.savefig('contact.png',dpi=150)
