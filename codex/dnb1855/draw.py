from contrast import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
z,x,y,i,j,v,d=load('2014-03-07.npz')
fig=plt.figure(figsize=(12,7),facecolor='#081a29')
milk='#fcf6e8';ash='#aec8d0';blue='#54d4d3';gold='#ffbc6b'
def note(a,b,s,c=milk,n=11,w='normal'):
 fig.text(a,b,s,color=c,fontsize=n,fontweight=w)
note(.054,.93,'SUOMI NPP    /    VIIRS DAY–NIGHT BAND                                    07 MAR 2014    •    18:55:37 UTC',blue,10,'bold')
note(.054,.851,'A light off Sumatra, in the original satellite scan',milk,24,'bold')
note(.054,.803,'Two adjacent detector readings stand out. They were recorded during the same scan.',ash,14)
cm=LinearSegmentedColormap.from_list('light',['#06101e','#112d41','#275971','#58c6c0','#fff1b3'])
for k,(l,n) in enumerate([(.054,45),(.357,5)]):
 a=fig.add_axes([l,.271,.277,.45]);a.set_axis_off()
 a.imshow(v[i-n:i+n+1,j-n:j+n+1],vmin=.10,vmax=1.,cmap=cm,interpolation='nearest')
 a.set_title(['01    Wider field','02    Native pixels'][k],loc='left',color=milk,fontsize=12,pad=10)
 if k==0:a.add_patch(Rectangle((n-5.5,n-5.5),11,11,ec=gold,fc='none',lw=1.4))
 else:
  for m,col in enumerate([gold,blue]):
   a.add_patch(Rectangle((n-.5,n-.5+m),1,1,ec=col,fc='none',lw=1.5))
   a.plot([n+.5,n+2.2],[n+m,n+m],lw=1,color=col)
   a.text(n+2.35,n+m+.11,['0.989','0.548'][m],color=milk,fontweight='bold',fontsize=10)
 note(l,.237,['91 × 91 samples','11 × 11 samples'][k],ash,10)
note(.68,.746,'03    Contrast by night',milk,12,'bold')
a=fig.add_axes([.69,.345,.254,.32],facecolor='none')
t=list(csv.DictReader(open('dates.csv')))
for k,q in enumerate(t):
 h=float(q['peak1']);a.bar(k,h,color=gold if k==8 else '#64889a',width=.7)
a.text(8,12.35,'March 7',color=gold,fontsize=10,ha='center')
a.set_xticks([0,8,17],['Feb 25','Mar 7','Mar 19']);a.set_yticks([0,4,8,12]);a.set_ylim(-.25,14)
a.tick_params(axis='both',colors=ash,labelsize=9,length=0,pad=5)
for s in a.spines.values():s.set_visible(False)
a.axhline(0,color=ash,lw=.7)
note(.68,.237,'Peak above local background¹',ash,10)
note(.054,.164,'The background median was 0.266 nW/cm²/sr. The source of the light is unknown.',milk,13,'bold')
note(.054,.101,'¹ Maximum within 1 km in units of local scatter. Bars represent 18 available nights, unevenly spaced. Native scan orientation.',ash,10)
note(.054,.053,'NASA LAADS DAAC    /    VNP02DNB and VNP03DNB, Collection 2    /    5.3686° N, 94.1292° E',blue,10)
fig.savefig('native.png',dpi=148)
