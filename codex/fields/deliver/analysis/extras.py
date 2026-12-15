from sweep import *
from figures import *
def montage():
 rows=list(csv.DictReader(open('sweep.csv')))
 cat=[a for a in rows if a['rank']=='1' or (float(a['threshold'])==5 and float(a['axis_ratio'])>=.35 and int(a['ring'])<=8 and int(a['peaks'])>=5)]
 fig,axes=plt.subplots(7,4,figsize=(10,18),dpi=110)
 fig.subplots_adjust(left=.02,right=.98,bottom=.045,top=.94,hspace=.25,wspace=.03)
 dat={n:(z,X,Y,lon,lat) for n,z,X,Y,lon,lat in rectangles()}
 for a,ax in zip(cat,axes.flat):
  n=a['block'];z,X,Y,lon,lat=dat[n]
  x,y=X[np.argmin(abs(lon-float(a['lon'])))],Y[np.argmin(abs(lat-float(a['lat'])))]
  draw(ax,(z,z>0,X,Y),x,y,r=300,ring=True)
  ax.set_title(f"{n}   t{a['threshold'][:1]} #{a['rank']}   {a['peaks']} / {a['ring']}",fontsize=10)
 for ax in list(axes.flat)[len(cat):]:ax.set_axis_off()
 print(len(cat))
 fig.text(.05,.975,'Exploratory scan beyond the archived contact centers',fontsize=16,weight='bold',color='#153b4a')
 fig.text(.05,.956,'Block, threshold, rank and counts inside 100 m / in the 100–300 m ring. Cyan bar, 100 m.',fontsize=11)
 fig.text(.05,.023,'Native Deep Tow displays, north up. GA / AusSeabed, 2018, CC BY 4.0. Each center is at least 500 m from listed records.',fontsize=9)
 fig.savefig('montage.png')
if __name__=='__main__':montage()
