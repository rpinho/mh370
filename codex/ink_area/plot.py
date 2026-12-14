from register import *
from matplotlib import pyplot as p
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
import matplotlib as mpl
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':'#102831','axes.labelcolor':'#395058','xtick.color':'#577079','ytick.color':'#577079'})
bg='#f6f5ef';dark='#142b35';f=p.figure(figsize=(12,7.5),facecolor=bg)
def text(x,y,s,sz=10,weight='normal',col=dark):
 f.text(x,y,s,fontsize=sz,weight=weight,color=col)
text(.055,.93,'MH370     /     SURVEY RECORDS                                        SOUTHERN INDIAN OCEAN     ·     PRIVATE RESEARCH',9,'bold','#35615d')
text(.053,.859,'A blank sonar map can hide a recorded contact',21,'bold')
text(.055,.814,'Fugro recorded FE0194 on 9 January 2017. The nearest visible imagery in the public AUV overview is 7.9 km away.',11)
X,Y=np.meshgrid(np.arange(886),np.arange(771))
a=np.asarray(Image.open('fig65.jpg'))
z=classify(a,50,22)
# Diagram shifted south one native pixel. Preserve all other campaigns in a second shade.
grid=np.where(z==1,2,z>0)
sites={r['site']:(float(r['lon']),float(r['lat']))for r in csv.DictReader(open('sites.csv'))}
limits=[92.46,92.943,-34.972,-34.595]
u=np.load('auv.npz')
left,top,dx,dy=u['grid'];i,j,k=u['ranges'].astype(int).T
x0,x1,y0,y1=limits
a0=int((x0-left)/dx)-5;a1=int((x1-left)/dx)+5
b0=int((top-y1)/dy)-5;b1=int((top-y0)/dy)+5
q=np.zeros((b1-b0,a1-a0))
for row,l,h in zip(i,j,k):
 if b0<=row<b1 and h>a0 and l<a1:q[row-b0,max(0,l-a0):h-a0]=1
for idx in [0,1]:
 off=.066+idx*.48
 ax=f.add_axes([off,.235,.412,.475])
 ax.set_facecolor('#e6e9e5')
 if idx==0:
  x=86+(np.arange(887)-.5-110)*12/719
  y=interp1d([109,252,398,547,701],[-32,-34,-36,-38,-40],fill_value='extrapolate')(np.arange(772)+.5)
  ax.pcolormesh(x,y,grid,cmap=ListedColormap(['#e6e9e5','#75c5d0','#ad4778']),shading='flat')
 else:
  ax.imshow(q,extent=(left+a0*dx,left+a1*dx,top-b1*dy,top-b0*dy),cmap=ListedColormap(['#e6e9e5','#197568']),interpolation='nearest',aspect='auto')
 ax.set_xlim(x0,x1);ax.set_ylim(y0,y1)
 ax.set_xticks([92.5,92.7,92.9],['92.5°E','92.7°E','92.9°E'])
 ax.set_yticks([-34.9,-34.8,-34.7,-34.6],['34.9°S','34.8°S','34.7°S','34.6°S'])
 ax.tick_params(length=0,pad=5,labelsize=8)
 ax.grid(color='white',alpha=.53,lw=.6)
 for sp in ax.spines.values():sp.set_visible(False)
 ax.set_title(['01    ATSB underwater vehicle campaigns','02    Geoscience Australia public imagery'][idx],loc='left',fontsize=12,weight='bold',pad=13)
 for key,d in [('A',(-25,13)),('B',(27,-2)),('C',(-32,0)),('12062',(-17,-23)),('FE0194',(-29,19)),('FE0196',(24,16))]:
  x,y=sites[key]
  ax.scatter([x],[y],zorder=5,s=44 if key.startswith('FE')else 26,marker='D'if key.startswith('FE')else'o',facecolor='#ffc253' if key.startswith('FE') else dark,edgecolor='white',linewidth=.9)
  ax.annotate(key,(x,y),xytext=d,textcoords='offset points',color=dark,fontsize=8,weight='bold',ha='center',va='center',bbox=dict(boxstyle='round,pad=.26',fc='#fffefa',ec='none'),arrowprops=dict(arrowstyle='-',lw=.95,color=dark))
 x,y=92.488,-34.943
 h=g.fwd(x,y,90,10000)[0]
 ax.plot([x,h],[y,y],color=dark,lw=2)
 ax.text((x+h)/2,y+.007,'10 km',ha='center',fontsize=8,weight='bold',bbox=dict(fc=bg,ec='none',pad=.8))
text(.066,.157,'Magenta   Fugro Equator     /     Blue   Other campaigns',9,'bold','#833659')
text(.546,.157,'Green   Visible vehicle imagery at 40 m overview scale',9,'bold','#116457')
text(.056,.094,'Circles mark test sites. Gold diamonds mark recorded sonar contacts. Neither map establishes which swaths passed quality checks.',10)
text(.056,.051,'Derived from ATSB AE-2014-054, Figure 65 (2017), and Geoscience Australia MH370 Phase 2 (2018, CC BY 4.0). Map symbols are approximate.',8,'normal','#51636c')
p.savefig('survey.png',dpi=180)
