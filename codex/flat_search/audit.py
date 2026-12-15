"""Post-selection artifact checks. Do not feed these back into the locked detector."""
from view import *
def diagnostic(z,X,Y,p):
 # A broad intensity step is estimated from paired strips on either side of candidate lines.
 angles=np.arange(180)
 t=np.linspace(-120,120,49)
 theta=np.deg2rad(angles)[:,None,None]
 offs=np.arange(-105,106,5)[None,:,None]
 x=offs*np.cos(theta)+t*np.sin(theta)
 y=-offs*np.sin(theta)+t*np.cos(theta)
 v=nd.map_coordinates(z,[(y-Y[0])/(Y[1]-Y[0]),(x-X[0])/(X[1]-X[0])],order=1)
 jump=np.median(v[:,4:]-v[:,:-4],axis=2)
 k,l=np.unravel_index(np.argmax(abs(jump)),jump.shape)
 az=angles[k];off=offs[0,l+2,0];a=np.deg2rad(az)
 d=abs(p[:,0]*np.cos(a)-p[:,1]*np.sin(a)-off)
 # Directional concentration in a circular Hann taper with 145 m radius. Exclude DC and single-pixel noise.
 xx,yy=np.meshgrid(np.arange(-150,151,5),np.arange(-150,151,5))
 grid=nd.map_coordinates(z,[(yy-Y[0])/(Y[1]-Y[0]),(xx-X[0])/(X[1]-X[0])],order=1)
 R=np.hypot(xx,yy)
 signal=(grid-nd.gaussian_filter(grid,5))*(1+np.cos(np.pi*np.minimum(R/145,1)))/2
 spectrum=abs(np.fft.fft2(signal,s=(128,128)))**2
 kx,ky=np.meshgrid(np.fft.fftfreq(128,5),np.fft.fftfreq(128,5))
 f=np.hypot(kx,ky);keep=(f>=1/120)&(f<=1/12)
 azs=np.rad2deg(np.arctan2(-ky,kx))%180
 bins=np.bincount(azs[keep].astype(int),weights=spectrum[keep],minlength=180)
 bins=nd.uniform_filter1d(bins,20,mode='wrap')*20/bins.sum()
 imax=np.unravel_index(np.argmax(np.where(keep,spectrum,0)),spectrum.shape)
 return dict(az=az,offset=off,jump=round(abs(jump[k,l]),2),onEdge15=int(sum(d<=15)),onEdge30=int(sum(d<=30)),count=len(p),direction=int(np.argmax(bins)),energy=round(float(bins.max()),4),wavelength=round(1/f[imax],1))
def run():
 out=[]
 for level in [5,4]:
  for j,row in enumerate(read('challenge'+str(level))):
   for s,(z,x,y,p,_) in enumerate(get(row,level)):
    if p is None:continue
    out.append(dict(level=level,rank=j+1,sensor='AUV' if s else 'DT',**diagnostic(z,x,y,p)))
 save('artifacts',out)
def lead():
 row=read('challenge5')[5];b=int(row['block'])
 x,y=xy(raster(1),b)
 z,X,Y=getblock(b,x,y)
 X-=X[int(row['col'])];Y-=Y[int(row['row'])]
 fig,axes=plt.subplots(1,2,figsize=(10,5.7),dpi=115)
 fig.subplots_adjust(left=.03,right=.97,top=.84,bottom=.085,wspace=.04)
 plot(axes[0],z,X,Y,430);plot(axes[1],z,X,Y,130)
 for ax in axes:ax.set_facecolor('#132f48')
 fig.text(.03,.929,'Field 6    /    Deep Tow only',fontsize=17,weight='bold',color='#17394d')
 fig.text(.03,.879,'35.61921°S, 92.42734°E. Both images come from the same mosaic.',fontsize=11)
 fig.text(.03,.037,'North up. Orange ring and cyan bar, 100 m. GA / AusSeabed, 2018, CC BY 4.0.',fontsize=10)
 fig.savefig('field6.png');plt.close(fig)
if __name__=='__main__':run();lead()
