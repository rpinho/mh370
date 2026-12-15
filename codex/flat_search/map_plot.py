"""Coverage maps and controls. Display longitude/latitude axes with local aspect ratio."""
from view import *
from matplotlib.collections import PatchCollection
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
def coverage_map():
 rows=read('coverage');stat={a['block']:a for a in read('stats')}
 fig,ax=plt.subplots(figsize=(10,9.1),dpi=118);fig.subplots_adjust(left=.096,right=.96,bottom=.14,top=.87)
 r=raster(1)
 for title,color,kind in [('Unavailable','#eadfd0',0),('Decoded, no qualifying terrain','#b5ccda',1),('At least one qualifying window','#377e8f',2)]:
  boxes=[]
  for row in rows:
   q=stat.get(row['block'])
   if (0 if q is None else 2 if int(q['flat']) else 1)!=kind:continue
   x,y=float(row['lon']),float(row['lat'])
   boxes.append(Rectangle((x-256*r.dx,y-256*r.dy),512*r.dx,512*r.dy))
  ax.add_collection(PatchCollection(boxes,facecolor=color,lw=.25,edgecolor='white',label=title))
 y=np.arange(-36,-35,.005);x=[pair(p,Case())[0] for p in y]
 ax.plot(x,y,ls='--',lw=1.8,color='#182e44',label='Paired timing arc')
 for j,row in enumerate(read('challenge5')):
  x,y=float(row['lon']),float(row['lat'])
  ax.scatter(x,y,facecolor='#ef792a',edgecolor='white',s=44,zorder=5)
 ax.scatter(92.8,-35.6,s=65,marker='x',color='#902e63',lw=2)
 ax.annotate('CSIRO reference',xy=(92.8,-35.6),xytext=(92.68,-35.658),fontsize=10,color='#902e63')
 ax.set_aspect(1.23);ax.autoscale();ax.set_ylim(-36,-35);ax.set_xlabel('Longitude east');ax.set_ylabel('Latitude')
 ax.grid(color='#d8e1e5',lw=.5);ax.set_axisbelow(True)
 fig.text(.08,.947,'Independent Deep Tow screen, 35–36°S',fontsize=19,weight='bold',color='#16394a')
 fig.text(.08,.91,'The 659 decoded blocks cover 4,495 km². Only small parts met all terrain and display requirements.',fontsize=11)
 fig.text(.09,.076,'Teal blocks contain eligible windows. Light blue blocks contain none. Tan blocks fell outside decoded ranges.',fontsize=10)
 fig.text(.09,.051,'Orange dots mark screened fields. The dashed line is the model arc. The separate CSIRO test lies outside the sample.',fontsize=10)
 fig.text(.09,.023,'Block metadata and terrain from Geoscience Australia / AusSeabed. CC BY 4.0.',fontsize=9)
 fig.savefig('coverage.png');plt.close(fig)
def examples():
 fig,axes=plt.subplots(2,3,figsize=(10,7.8),dpi=116)
 fig.subplots_adjust(left=.02,right=.98,top=.855,bottom=.062,hspace=.15,wspace=.04)
 for ax,row in zip(axes.flat,read('controls')):
  name=row['block'];x,y=sites()[name]
  z,X,Y=getblock(name,x,y)
  a,q,g=seam(z,X,Y,0,0);res,good,s=signal(z,X,Y)
  p=patches(res,good,X,Y,5)
  v=p[(np.linalg.norm(p,axis=1)<=100)&outside(p,a,q)]
  assert len(v)==int(row['free5'])
  plot(ax,z,X,Y,255,v,(a,q))
  ax.set_title(f"{name}    {len(v)} off edge, {float(row['relief']):.1f} m",fontsize=10)
 fig.text(.03,.94,'Checks on six archived contacts',fontsize=17,weight='bold',color='#17394d')
 fig.text(.03,.90,'No control passes all requirements. Titles show retained peaks and relief within 300 m.',fontsize=11)
 fig.text(.03,.026,'North up. Ring and bar, 100 m. Native 5 m Deep Tow displays. GA / AusSeabed, 2018, CC BY 4.0.',fontsize=9)
 fig.savefig('controls.png');plt.close(fig)
if __name__=='__main__':coverage_map();examples()
