from view import *
fig,axes=plt.subplots(6,6,figsize=(11,12),dpi=95)
fig.subplots_adjust(left=.01,right=.99,bottom=.01,top=.97,hspace=.12,wspace=.02)
for ax in axes.flat:ax.set_axis_off()
for j,row in enumerate(read('challenge4')):
 z,x,y,p,s=get(row,4)[0];ax=list(axes.flat)[j]
 plot(ax,z,x,y,250)
 ax.set_title(f"{j+1} DT",fontsize=8)
fig.savefig('overview.png')
