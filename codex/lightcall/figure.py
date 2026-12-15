import csv,os,math
from pathlib import Path
from collections import defaultdict
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
base=Path(os.environ.get('MH_ROOT','..'))
loc=list(csv.DictReader(open(base/'displaced'/'displaced.csv')))
by=defaultdict(list)
for r in csv.DictReader(open('early.csv')):by[r['i']].append(r)
groups=defaultdict(list)
for r in loc[1:]:
 a=math.radians(float(r['angle']));s=float(r['r'])/1000
 z=by[r['i']]
 n=0
 if z:
  assert len(z)==8;n=1
  if all(t['pass1']=='1'for t in z):
   n=2
   if max(float(t['allcall'])for t in z)<=7:n=3
 groups[n].append((s*math.sin(a),s*math.cos(a)))
assert list(map(lambda i:len(groups[i]),range(4)))==[1922,112,8,6]
bg='#faf9f5';ink='#142b39';gray='#546773';cols=['#cdd4d5','#388698','#173957','#cf4e27']
fig=plt.figure(figsize=(11,6.3),facecolor=bg)
def t(x,y,s,size,color=ink,**kw):fig.text(x,y,s,size=size,color=color,**kw)
t(.05,.932,'MH370     /     SUMATRA     /     7 MARCH 2014     ·     18:55 UTC',10,gray,weight='bold')
t(.05,.85,'Could other starting points fit the radio data?',23,weight='bold')
t(.05,.794,'Each dot starts a flight to the same assumed crossing at 37.75°S. The star marks the proposed aircraft position.',11,gray)
for i,(x,lim,tick,title) in enumerate([(.05,53,25,'2,048 alternate starting points'),(.52,17,8,'Closer view of the same test')]):
 ax=fig.add_axes([x,.175,.32,.5],aspect='equal',facecolor=bg)
 ax.set(xlim=(-lim,lim),ylim=(-lim,lim),xticks=[-tick,0,tick],yticks=[-tick,0,tick])
 ax.tick_params(length=0,labelsize=9,pad=5,colors=gray)
 ax.set_title(title,size=12,color=ink,pad=10,weight='bold')
 for sp in ax.spines.values():sp.set_visible(False)
 ax.grid(color='#e2e4df',linewidth=.8);ax.set_axisbelow(True)
 for rad in [10,50]:ax.add_patch(Circle((0,0),rad,fill=False,color='#b5bdbc',ls='--',lw=.9))
 for j in range(4):
  xx,yy=zip(*groups[j])
  ax.scatter(xx,yy,s=([5,12,22,28]if not i else [12,23,36,65])[j],color=cols[j],lw=.4 if j>1 else 0,edgecolor=bg,zorder=3+j)
 ax.scatter(0,0,marker='*',s=158,color=ink,zorder=8)
 ax.set_xlabel('East of proposed point (km)',color=gray,size=9)
 ax.set_ylabel('North (km)',color=gray,size=9)
for x,j,k,v in [(.366,1,'126','fit the later\ntiming data'),(.832,2,'14','also fit the first\ncall reading'),(.832,3,'6','fit all 51 call\nreadings too')]:
 y=.548 if j<3 else .345
 t(x,y,k,23,cols[j],weight='bold');t(x,y-.074,v,10)
t(.05,.032,'The dashed inner circle is the 10 km sampling limit. No alternatives were tested inside it. These are model checks, not a search area.',9,gray)
fig.savefig('alternatives.png',dpi=185)
