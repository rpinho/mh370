"""Optional illustration of the sensitivity in decay.csv. Run separately with Matplotlib."""
import csv, numpy as np
import matplotlib.pyplot as plt
read=lambda f:list(csv.DictReader(open(f+'.csv')))
t=np.array([float(x['seconds'])for x in read('measurements')])
x=np.linspace(33,65,801)
fig,ax=plt.subplots(figsize=(9,5.1),dpi=160)
fig.subplots_adjust(left=.105,right=.958,top=.77,bottom=.20)
navy='#152f43'
fig.text(.065,.90,'One reading separates the two climb schedules',color=navy,weight='bold',size=16)
fig.text(.065,.84,'Largest absolute frequency error across five ordinary R1200 bursts, 18:27–18:28 UTC',color=navy,size=10.7)
for k,name,color in [('direct','Immediate climb','#ba4a2c'),('hold','Later climb','#00776c')]:
 r=[q for q in read('epochs')if q['kind']==k and q['height']=='R1'][:8]
 err=np.array([float(a['residual_hz'])for a in r])
 y=np.max(abs((err[:,None]-err[1]*np.exp(-(t-t[1])[:,None]/x))[[2,3,4,5,7]]),axis=0)
 ax.plot(x,y,color=color,lw=2.7)
 z=54.2;v=np.interp(z,x,y)
 ax.scatter([z],[v],color=color,s=32,zorder=10)
 ax.text(53.8 if k=='direct' else 54.7,v+.28 if k=='direct' else v-.44,name+'  %.2f Hz'%v,ha='right' if k=='direct' else 'left',color=color,size=9.1,weight='bold',bbox=dict(facecolor='white',alpha=.88,edgecolor='none',pad=1.1))
ax.axvline(54.2,color='#8197a2',ls=':',zorder=-1)
ax.axhline(7,color=navy,ls='--',lw=1.1)
ax.text(33.3,7.28,'7 Hz diagnostic',color=navy,size=9)
ax.axvspan(39.702,42.878,color='#deebee',zorder=-2)
ax.set(xlim=(33,65),ylim=(0,14),xticks=[35,40,45,50,54.2,60,65],xticklabels=['35','40','45','50','54.2','60','65'],xlabel='Assumed oscillator decay time (seconds)',ylabel='Peak absolute error (Hz)')
ax.spines[['top','right']].set_visible(False)
ax.grid(axis='y',alpha=.17)
ax.tick_params(colors=navy)
fig.text(.065,.037,'Shading marks where both pass. R1 heights, amplitude set by the acknowledgement, no added frequency bias.',fontsize=9,color=navy)
fig.savefig('mh370-frozen-routes.png',facecolor='white')
