import csv
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
def read(f):return list(csv.DictReader(open(f+'.csv')))
fig,(ax,bx)=plt.subplots(2,1,figsize=(8.8,6.15),dpi=160,gridspec_kw={'height_ratios':[1,1.05]})
fig.subplots_adjust(left=.23,right=.94,top=.82,bottom=.16,hspace=.96)
navy='#18354a';teal='#00796d';rust='#b44328'
fig.text(.045,.929,'The assumed fuel and drag laws change the result',color=navy,size=16,weight='bold')
fig.text(.045,.857,'When usable fuel runs out, in seconds before the first final burst',color=navy,size=11,weight='bold')
for a in (ax,bx):
 a.spines[['top','left','right']].set_visible(False)
 a.spines['bottom'].set_color('#bbcbd4');a.tick_params(axis='both',colors=navy,labelsize=9,length=0,pad=6)
 a.grid(axis='x',color='#e8edf0',lw=.7)
ax.axvspan(90,150,color='#d2e6eb')
ax.text(156,3.16,'90–150 s test window',color='#46717e',size=8.5)
for j,(name,color,d) in enumerate([('432',rust,.13),('433',teal,-.13)]):
 for n,k in enumerate(('polar500','distance','curve','linear')):
  x=float(next(r['duration']for r in read('fuel')if r['id']==name and r['model']==k and r['dt']=='0.5'))
  ax.scatter(x,3-n+d,s=42,color=color,zorder=4,marker='o' if j==1 else 's',label=('Path '+name)if not n else '')
ax.set(xlim=(0,751),ylim=(-.48,3.65),yticks=[3,2,1,0],yticklabels=['Study 8 drag','Table · speed/range','Table · cubic','Table · linear'])
ax.legend(loc='upper right',ncol=2,fontsize=9,frameon=False,handletextpad=.1,columnspacing=.8)
fig.text(.045,.467,'Path 433 at 97 seconds  ·  worst error across the two final frequencies (Hz)',color=navy,size=11,weight='bold')
bx.axvspan(0,6.5,color='#d2e6eb')
for j,k in enumerate(('reference','alternative','study8')):
 for w in ('R1','R2'):
  rows=[x for x in read('drag_fixed')if x['drag']==k and x['w']==w]
  for i,q in enumerate(rows):
   bx.scatter(float(q['delta_hz']),2-j+(.105 if w=='R1'else -.105)+(i-2.5)*.027,edgecolors='white',linewidth=.45,color=teal if j==0 else rust,s=30,zorder=5)
bx.text(7.25,2.21,'6.5 Hz tight limit',color='#46717e',size=8.5)
bx.set(xlim=(0,65),ylim=(-.49,2.58),yticks=[2,1,0],yticklabels=['Inherited drag','Alternative drag','Study 8 drag'])
fig.text(.045,.035,'The top panel allows 500 kg unusable in Study 8 and all fuel available in the table estimates.\nThe lower panel holds six schedules and receiver corrections fixed across two weather fields.',size=9,color=navy)
fig.savefig('mh370-terminal.png',facecolor='white')
