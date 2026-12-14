from native import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def art():
 fig,axs=plt.subplots(2,3,figsize=(12,8.75),dpi=120,facecolor='#f8f8f4')
 fig.subplots_adjust(left=.06,right=.98,bottom=.1,top=.86,wspace=.22,hspace=.26)
 fig.text(.06,.93,'Enclosed omissions in the Go Phoenix display',size=20,fontweight='bold',color='#153344')
 fig.text(.06,.889,'Native 5 m product    /    Local distances in km    /    White circles mark 120 m from each overview center',size=11,color='#354f59')
 a=0
 for n,x,y in candidates():
  if n not in ['C3','C5','C6','C7','C8','C10']:continue
  r=1500 if n in ['C3','C5','C6']else 750
  patch=get(x,y,r)[3]
  l,t,dx,dy,v=patch
  ref=np.load('tiles.npz')['ref'][3]
  j=round((l-ref[0])/dx);i=round((ref[1]-t)/dy)
  z=np.load('tiles.npz');out=np.zeros_like(v)
  for ii in range(i,i+v.shape[0],512):
   for jj in range(j,j+v.shape[1],512):
    name='t3_'+str((ii//512)*int(ref[6])+jj//512)
    d=np.frombuffer(zlib.decompress(z[name].tobytes()[4:-4]),'<u2').reshape(512,512)
    out[ii-i:ii-i+512,jj-j:jj-j+512]=np.where(d==256,0,d)
  if n in ['C7','C8']:
   q=next(d for d in read('pairs')if d['n']==n);oldx,oldy=x,y;x=(oldx+float(q['x']))/2;y=(oldy+float(q['y']))/2
  else:oldx,oldy=x,y
  grid=np.arange(-r,r+1,4);X,Y=np.meshgrid(grid,grid)
  tf=Transformer.from_crs(f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',4326,always_xy=True)
  u,w=tf.transform(X,Y);ii=np.floor((t-w)/dy).astype(int);jj=np.floor((u-l)/dx).astype(int)
  valid=(ii>=0)&(ii<out.shape[0])&(jj>=0)&(jj<out.shape[1]);val=np.zeros_like(X);val[valid]=out[ii[valid],jj[valid]];cmap=plt.get_cmap('gray').copy();cmap.set_bad('#126362')
  ax=axs.ravel()[a];a+=1;ax.imshow(np.ma.masked_equal(val,0),origin='lower',extent=[-r/1000,r/1000,-r/1000,r/1000],cmap=cmap,vmin=10,vmax=np.percentile(val[val>0],98))
  if not valid.all():ax.imshow(np.ma.masked_where(valid,np.zeros_like(X)),cmap="gray",origin="lower",extent=[-r/1000,r/1000,-r/1000,r/1000])
  ax.add_patch(plt.Circle(((oldx-x)*92,(oldy-y)*111),.12,fc='none',ec='white',lw=1.2))
  ax.set_title(f'{n}    {abs(oldy):.4f}° S   {oldx:.4f}° E',fontsize=10,fontweight='bold')
  ax.tick_params(labelsize=8)
 fig.text(.06,.032,'Geoscience Australia.  MH370 Phase 2, Governments of Australia, Malaysia and the People’s Republic of China, 2018. CC BY 4.0.',fontsize=9)
 fig.savefig('gallery.png')
if __name__=='__main__':art()
