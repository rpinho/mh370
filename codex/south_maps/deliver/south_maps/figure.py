from tables import *
from adjacent import crop
os.environ['MPLCONFIGDIR']=str(work/'mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import shapely as sh
from matplotlib.patches import Circle
def chart():
 data=rows('pairs')
 fig=plt.figure(figsize=(11,8.25),dpi=120)
 ax=fig.add_axes([.068,.165,.875,.675])
 layers=json.load(open('area_excerpt.geojson'))['features']
 for f,fc,ec in zip(layers,['#c3e0e1','#e6dfc6'],['#6b9894','#bba57b']):
  g=sh.geometry.shape(f['geometry'])
  for poly in sh.get_parts(g):
   ax.fill(*poly.exterior.xy,color=fc,ec=ec,lw=.65)
   for ring in poly.interiors:ax.fill(*ring.xy,color='#fff',ec='none')
 for u in data:
  x=float(u['burst_lon']);y=float(u['burst_lat']);v=float(u['impact_lon']);w=float(u['impact_lat'])
  h=u['burst_label']=='38.1'
  ax.plot([x,v],[y,w],color='#b05539' if h else '#4a7582',lw=2.3 if h else 1.15)
  ax.scatter(x,y,c='#124e62',ec='white',s=62,zorder=4)
  ax.scatter(v,w,c='#d0692e',marker='D',ec='white',s=60,zorder=4)
  ax.text(x+.09,y-.135,u['burst_label']+'°S',fontsize=9,color='#1a4457',weight='bold' if h else 'normal')
 ax.set_axisbelow(True);ax.grid(lw=.6,color='#e0e5e6')
 ax.set_aspect(1.26);ax.set_xlim(85.6,92.06);ax.set_ylim(-39.47,-35.57)
 ax.set_xlabel('Longitude east');ax.set_ylabel('Latitude')
 ax.text(85.84,-36.14,'Each pair is about 82.45 km apart.',weight='bold',fontsize=13,color='#143f53')
 ax.text(85.84,-36.38,'Connecting lines show displacement only.',fontsize=10,color='#143f53')
 ax.text(85.84,-36.64,'Nominal positions in a conditional flight model.',fontsize=10,color='#143f53')
 fig.text(.065,.936,'The burst location and modeled impact are different points',fontsize=19,color='#143f53',weight='bold')
 fig.text(.065,.89,'Blue circles mark the first terminal burst. Orange diamonds mark the water endpoint. Both have archived sonar.',fontsize=11)
 fig.text(.065,.075,'Teal shows the reconstructed Australian-led footprint. Tan shows the 2018 Site 1 estimate. Neither gives local sonar quality.',fontsize=10)
 fig.text(.065,.04,'Source boundaries from MH370 Map. Numbers label the first-burst latitude of each simulation.',fontsize=9)
 fig.savefig('pairs.png');plt.close(fig)
def examples():
 fig,axes=plt.subplots(4,5,figsize=(12,10.9),dpi=114)
 fig.subplots_adjust(left=.049,right=.96,top=.875,bottom=.071,wspace=.047,hspace=.23)
 sites={n:(x,y) for n,x,y in points()}
 for j,u in enumerate(rows('pairs')):
  label=u['burst_label']
  for k,role in enumerate(['first','landing']):
   name=label+'_'+role
   X,Y,Z=crop(name,*sites[name]);dx,dy=X[1]-X[0],Y[0]-Y[1]
   ax=axes[j//5*2+k,j%5]
   ax.imshow(Z,cmap='gray',vmin=0,vmax=255,interpolation='nearest',extent=[X[0]-dx/2,X[-1]+dx/2,Y[-1]-dy/2,Y[0]+dy/2])
   ax.set_xlim(-198,198);ax.set_ylim(-198,198);ax.set_axis_off()
   ax.add_patch(Circle((0,0),35,fill=False,lw=1,edgecolor='#096389' if k==0 else '#cb561d'))
   ax.plot([-170,-70],[-166,-166],color='#08f8e1',lw=3)
   ax.set_title(f"{label}°S    "+['Burst','Impact'][k],fontsize=10.5,color=['#124e62','#b75021'][k],weight='bold')
 fig.text(.055,.95,'Native Deep Tow imagery at all twenty coordinates',fontsize=19,color='#143f53',weight='bold')
 fig.text(.055,.918,'Each pair is labeled by first-burst latitude. Circles mark the test positions. Cyan bars span 100 m.',fontsize=11)
 fig.text(.055,.036,'North up. Native 5 m displays, full 0–255 scale. Geoscience Australia / AusSeabed, 2018, CC BY 4.0.',fontsize=9)
 fig.savefig('sonar.png');plt.close(fig)
if __name__=='__main__':
 if not Path('area_excerpt.geojson').exists():
  fs=json.load(open(root/'north'/'areas.geojson'))['features']
  Path('area_excerpt.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=[fs[0],fs[6]])))
 chart();examples()
