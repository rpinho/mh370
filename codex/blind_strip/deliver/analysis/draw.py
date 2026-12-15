"""Descriptive plot of pre-specified holdouts and the strongest shared alternative."""
from evaluate import *
os.environ['MPLCONFIGDIR']=str(Path.cwd()/'mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def draw():
 model=json.loads(Path('original.json').read_text())
 d=get(False);V=apply(d,model);th=model['threshold']
 km=d['km'][:,0];ok=d['good'];comp=np.argmin(abs(offsets+6600))
 navy='#102f46';gray='#738799';gold='#b64d19';teal='#087670'
 plt.rcParams.update({'text.color':navy,'axes.labelcolor':navy,'xtick.color':navy,'ytick.color':navy,'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
 fig,ax=plt.subplots(2,2,figsize=(11.8,7.35),gridspec_kw={'height_ratios':[1.5,1]})
 fig.subplots_adjust(left=.08,right=.98,top=.79,bottom=.13,hspace=.58,wspace=.13)
 fig.text(.02,.94,'A parallel strip often scores higher than the mapped one',weight='bold',size=18)
 fig.text(.02,.896,'Each dot is a 400 × 160 m patch compared with two flanks. Higher scores resemble the training strip. Markers are offset for visibility.',size=11)
 for col,(end,name,indices) in enumerate([('NE','Northeast',km<=24),('SW','Southwest',km>=80)]):
  a=ax[0,col];good=indices&ok[:,target]
  a.set_title(name,loc='left',fontsize=12,weight='bold')
  ctrl=good[:,None]&ok&candidate
  a.scatter(d['km'][ctrl],V[ctrl],s=5,color='#c6d4dd',label='Other patches',rasterized=True)
  a.axhline(th,ls='--',lw=1,color=gray,label='Cutoff')
  for j,color,mark,label in [(target,teal,'o','Mapped strip'),(comp,gold,'D','6.6 km northwest')]:
   sel=good&ok[:,j];a.scatter(km[sel] + (-.1 if j==target else .1),V[sel,j],color=color,s=40,marker=mark,label=label,edgecolor='white',linewidth=.6,zorder=3)
  a.set_xlim(km[indices].min()-.6,km[indices].max()+.6);a.set_xticks(km[indices][::2]);a.set_xlabel('Distance along strip (km)')
  a.set_ylim(-2.1,1.5);a.set_yticks(np.arange(-2,1.6,.5))
  if col==0:a.set_ylabel('Texture score');a.legend(loc='upper left',bbox_to_anchor=(-.02,1.32),ncol=4,frameon=False)
  else:a.set_yticklabels([])
  for j in km[indices&~good]:a.axvspan(j-.5,j+.5,color='#eef0f3')
  a=ax[1,col];a.set_title('Median display level across each strip',loc='left',fontsize=11,weight='bold')
  for j,color in [(0,teal),(-6600,gold)]:
   rows=[x for x in read('profiles') if x['end']==end and int(x['offset'])==j]
   a.plot([float(r['across']) for r in rows],[float(r['median']) for r in rows],color=color,lw=1.8)
  for j in [-400,0,400]:a.axvspan(j-80,j+80,color='#edf3f5',zorder=-2)
  a.set_xticks([-400,-200,0,200,400]);a.set_xlim(-480,480);a.set_ylim(0,205)
  a.set_xlabel('Cross-track position (m)');a.set_yticks([0,50,100,150,200])
  if col==0:a.set_ylabel('Display level')
  else:a.set_yticklabels([])
  for a in ax[:,col]:
   a.tick_params(length=0);a.grid(axis='y',color='#e5ebef',lw=.7);a.set_axisbelow(True)
 fig.text(.02,.033,'The comparison line was selected after inspecting 76 offsets. Shading marks excluded stations above and sampled bands below.',size=9,color=gray)
 fig.savefig('diagnostic.png',dpi=155);plt.close(fig)
if __name__=='__main__':draw()
