import csv
import numpy as np
import matplotlib.pyplot as plt
a=list(csv.DictReader(open('validation.csv')))
fig,ax=plt.subplots(figsize=(8.7,4.7),dpi=155)
fig.subplots_adjust(left=.242,right=.916,top=.71,bottom=.21)
navy='#173650';teal='#087869';rust='#af4a30';gray='#708498'
fig.text(.04,.90,'Finer sampling recovers more simulated arrivals',size=16,color=navy,weight='bold')
fig.text(.04,.826,'Events detected out of 180 on the same 14 recordings, using the 20,000 ft reference arc',size=10.8,color=navy)
for i,(key,label,c) in enumerate([('coarse','0.5° and 5 s',gray),('fine','0.05° and 1 s',teal),('fine_omit_one','Fine grid, one island omitted',rust)]):
 x=[int(next(q['hits'] for q in a if q['label']==t and q['mode']==key))for t in ['exact','jitter','shuffled']]
 y=np.array([2,1,0])+.24*(1-i)
 ax.barh(y,x,color=c,label=label,height=.192,zorder=4)
 for xx,yy in zip(x,y):ax.text(xx+2.1,yy,str(xx),va='center',fontsize=9.5,weight='bold',color=c)
ax.set(yticks=[0,1,2],yticklabels=['Shuffled times','Up to ±8 s variation','Exact travel times'],xlim=(0,195),xticks=[0,45,90,135,180])
ax.tick_params(length=0,pad=6,labelsize=10,colors=navy)
ax.grid(axis='x',color='#dce5eb',linewidth=.85)
ax.spines[:].set_visible(False)
ax.legend(loc='lower left',bbox_to_anchor=(-.3,.99),ncol=3,fontsize=9.5,frameon=False,columnspacing=1.2,handlelength=1.1)
fig.text(.04,.055,'The six island channels received strong, five-second pulses. These trials measure detector performance on\nthe recorded noise. They cannot establish how much of an aircraft impact would reach the stations.',size=9.2,color=navy)
fig.savefig('mh370-seismic.png',facecolor='white')
