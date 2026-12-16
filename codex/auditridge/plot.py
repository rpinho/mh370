import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt,numpy as np,csv
fig=plt.figure(figsize=(11.6,6.35),facecolor='#f7f8f5')
ink='#152e45';green='#00786f';red='#ae4e1b'
def text(x,y,msg,size,**kw):fig.text(x,y,msg,fontsize=size,color=ink,**kw)
text(.056,.917,"Two ridge comparisons give different answers",21,weight='bold')
text(.056,.86,"Positive values mean more transmission loss. Each panel compares modeled quantities in decibels.",11)
a=fig.add_axes([.075,.265,.406,.47]);b=fig.add_axes([.568,.265,.405,.47])
for ax in [a,b]:
 ax.set_facecolor('#f7f8f5');ax.set_axisbelow(True);ax.grid(axis='y',color='#dce0df');ax.spines[:].set_visible(False)
 ax.tick_params(length=0,labelsize=9,pad=5,colors=ink)
for ax,labels,series,low,hi,ticks in [
 (a,['5,200–5,500','5,800–6,000','6,000–6,400'],[('chart','Curtin figure',ink),('301.61_1100_1','Replay',green),('301.61_1100_2','Half steps',red)],-15,8,[-15,-10,-5,0,5]),
 (b,['50–150','100–300','200–400'],[('rise_2703.85','Vergoz figure',ink),('fwd500_800','800 m',green),('fwd500_1500','1,500 m',red)],0,22,[0,5,10,15,20])]:
 ax.axhline(0,color=ink,lw=.9)
 for j,(key,nm,col)in enumerate(series):
  if ax==a:vals=[float(v['delta_db']) for v in csv.DictReader(open('bearings.csv')) if v['source']==key and v['aggregation']=='median'][:3]
  else:vals=[float(v['step']) for v in sorted(csv.DictReader(open('rise_steps.csv')),key=lambda r:int(r['inner']))if v['case']==key and v['grid']!='1' and v['aggregation']=='median']
  ax.bar(np.arange(3)+(j-1)*.24,vals,.218,color=col,label=nm,zorder=2)
 ax.set(xticks=range(3),xticklabels=labels,ylim=(low,hi),yticks=ticks)
 ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.216),frameon=False,fontsize=9,handlelength=1.2,columnspacing=1.4)
a.set_title('Chagos–Laccadive  /  20 Hz',loc='left',size=13,color=ink,pad=15,weight='bold')
b.set_title('Rio Grande Rise  /  7 Hz',loc='left',size=13,color=ink,pad=15,weight='bold')
a.set_xlabel('Range from HA01 (km)   •   302.36° minus 301.61°',color=ink,labelpad=7)
b.set_xlabel('Distance either side of crest (km)   •   after minus before',color=ink,labelpad=7)
text(.056,.046,'Medians from published curves and new simulations. Depth labels conflict in the Rio figure. Neither panel measures aircraft detectability.',9)
plt.savefig('ridge.png',dpi=175)
