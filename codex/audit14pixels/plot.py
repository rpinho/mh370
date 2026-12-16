import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none','svg.hashsalt':'MHcoverage'})
ink='#112c42';sea='#106e77';sand='#f2c494';light='#456077';red='#a53f25'
d=dict(np.load('cell.npz'))
x=d['lon'];y=d['lat'];delta_x=d['dx'];delta_y=-d['dy']
edge=float(np.load('detail.npz')['edge'])
i=np.rint((y-y.min())/delta_y).astype(int);j=np.rint((x-x.min())/delta_x).astype(int)
extent=(x.min()-delta_x/2,x.max()+delta_x/2,y.min()-delta_y/2,y.max()+delta_y/2)
fig=plt.figure(figsize=(11.5,6.8),dpi=135,facecolor='#f9fbfc')
def text(x,y,t,size=11,col=ink,weight='normal',**kwargs):
 fig.text(x,y,t,color=col,fontsize=size,weight=weight,**kwargs)
text(.053,.941,'MH370    /    STUDIES 14 AND 17                                     DELAYED TURN    ·    +10 TO +15 NM',10,sea,'bold')
text(.053,.866,'The apparent gap follows a map edge',23,ink,'bold')
text(.053,.81,'The cropped mask ends at 94.345°E. The original Go Phoenix image continues across that boundary.',12)
for k,left in enumerate([.055,.545]):
 a=fig.add_axes([left,.252,.40,.427])
 a.set_facecolor('white')
 v=d['source'].astype(float) if not k else d['native']/49
 arr=np.full((i.max()+1,j.max()+1),np.nan)
 arr[i,j]=v
 a.imshow(arr,extent=extent,aspect=1.21,origin='lower',interpolation='nearest',cmap=mpl.colors.LinearSegmentedColormap.from_list('f',[sand,sea]),vmin=0,vmax=1)
 a.axvline(edge,color=red,ls=(0,(4,3)),lw=1.5)
 a.set_xlim(94.06,94.55);a.set_ylim(-34.261,-33.988)
 a.set_xticks([94.1,94.3,94.5],['94.1°E','94.3°E','94.5°E'])
 a.set_yticks([-34.25,-34.125,-34.0],['34.25°S','34.125°S','34°S'])
 a.tick_params(colors=light,labelsize=9,length=2)
 for spine in a.spines.values():spine.set_color('#cfdae1')
 text(left,.729,('Published mask' if k==0 else 'Native imagery'),14,ink,'bold')
 text(left+.392,.729,('63.4%' if k==0 else '99.2%'),16,sea,'bold',ha='right')
 text(left,.155,('Rank 2 of 960' if k==0 else 'Rank 36 of 960'),12,ink,'bold')
 text(left+.39,.155,('2.04% of residual' if k==0 else '0.89% of residual'),11,light,ha='right')
for pos,color,caption in [(.055,sea,'Inside mask'),(.237,sand,'Outside mask')]:
 fig.add_artist(mpl.patches.Rectangle((pos,.084),.017,.023,facecolor=color,transform=fig.transFigure))
 text(pos+.023,.085,caption,10)
fig.add_artist(mpl.lines.Line2D([.425,.453],[.096,.096],transform=fig.transFigure,color=red,ls='--',lw=1.5))
text(.46,.085,'Crop edge',10)
text(.61,.085,'Image presence cannot establish acceptance.',10,red,'bold')
text(.055,.029,'Study 14 grid and priors  •  49 native samples per terrain pixel  •  GA Phase 2 imagery © Commonwealth of Australia 2018, CC BY 4.0',9,light)
fig.savefig('mask.png')
