import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r={(int(q['az']),int(q['km'])):float(q['score']) for q in csv.DictReader(open('spokes.csv')) if q['skip']=='1'}
ink='#102b42'
fig,axes=plt.subplots(1,2,figsize=(11.5,5.25),sharey=True,facecolor='white')
fig.subplots_adjust(left=.087,right=.966,top=.67,bottom=.24,wspace=.115)
fig.text(.046,.90,'How far can the same flight shift and still fit the signals?',size=18,weight='bold',color=ink)
fig.text(.046,.828,'MH370    /    Fixed air-relative motion    •    Earlier positions vary    •    Each dot is a separate test',size=11,color='#506578')
for ax,(h,w,title,note) in zip(axes,[(48,40,'Along the timing arc','81 of 81 pass'),(138,5,'Across the timing arc','5 of 11 pass in this view')]):
 x=list(range(-w,w+1)); y=[r[h+180*(j<0),abs(j)]for j in x]
 ax.axhspan(0,1,color='#ebf7f5');ax.axhline(1,ls=(0,(4,3)),color='#687d86',lw=1)
 ax.plot(x,y,color='#82a3a7',lw=1.3)
 ax.scatter(x,y,s=14 if w==40 else 50,c=['#087c76' if v<=1 else '#bc4525'for v in y],zorder=5)
 ax.set_xlim(-1.055*w,1.055*w);ax.set_ylim(0,1.55)
 ax.set_xticks(range(-w,w+1,10 if w==40 else 1));ax.set_yticks([0,.25,.5,.75,1,1.25,1.5])
 ax.set_title(title,loc='left',fontsize=13,color=ink,weight='bold',pad=10)
 ax.text(.5,.165,note,ha='center',transform=ax.transAxes,fontsize=12,color='#08625d',weight='bold')
 ax.set_xlabel(f'{h+180}°    ←    offset in km    →    {h}°',color=ink,labelpad=8)
 ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=5,colors='#486173')
axes[0].text(-39,1.06,'Pass threshold',color='#486173')
axes[0].set_ylabel('Largest error / tolerance',color=ink,labelpad=8)
fig.text(.046,.042,'Different horizontal scales. Both tests extend to ±40 km. The right panel shows the central 10 km. No wreckage is identified.',size=10,color='#506578')
fig.savefig('width.png',dpi=165)
