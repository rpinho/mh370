from shapes import *
from scipy.spatial import cKDTree
def pixel_bound():
 xy=[]
 for k,(L,T,dx,dy,z)in enumerate(load()):
  i,j=np.nonzero((z>0)&~binary_erosion(z>0))
  X=L+(j+.5)*dx;Y=T-(i+.5)*dy
  u,v=tf.transform(X,Y)
  xy.append(np.stack([u,v],1))
 points=np.concatenate(xy)
 tree=cKDTree(points)
 best=tree.query([0,0])[0]
 print('center',best)
 x=np.array([0]);y=np.array([0]);a=500.
 for _ in range(19):
  projected=tree.query(np.stack([x,y],1))[0]
  # a local AEQD projection inflates distance locally on this convex WGS84 patch
  d=projected+a*np.sqrt(2)
  best=max(best,projected.max()*.999999)
  retain=d>=best
  if not retain.any():raise ValueError('lost incumbent')
  if d.max()-best<.02:break
  x=x[retain];y=y[retain];a=a/2
  x=np.repeat(x,4)+np.tile([-a,-a,a,a],len(x))
  y=np.repeat(y,4)+np.tile([-a,a,-a,a],len(y))
  assert len(x)<50000
 j=projected.argmax()
 u,v=back.transform(x[j],y[j])
 print('±500 m square, pixel centers',best,d.max(),'local',x[j],y[j],'WGS84',u,v)
 assert d.max()-best<.03
 # all native centers in neighborhood, per layer. Histogram detects no-data convention errors.
 for k,(L,T,dx,dy,z)in enumerate(load()):
  i,j=np.nonzero(z>0)
  X=L+(j+.5)*dx;Y=T-(i+.5)*dy
  m=(((X-u)*86500)**2+((Y-v)*109000)**2<1100**2)
  if m.any():print(k,'closest',min(g.inv(*np.broadcast_arrays(u,v,X[m],Y[m]))[2]))
 with np.load('tiles.npz')as z:
  for k,(_,_,_,_,_,_,_,sz)in enumerate(z['ref']):
   values=np.concatenate([np.frombuffer(zlib.decompress(z[key].tobytes()[4:-4]),dtype=('<u2'if sz==2 else 'u1'))for key in z.files if key.startswith(f't{k}_')])
   print(k,'unique',len(np.unique(values)),'zero',int((values==0).sum()),'256',int((values==256).sum()),'n',len(values))
def graphics():
 import matplotlib
 matplotlib.use('Agg')
 from matplotlib import pyplot as plt
 from matplotlib.patches import Circle
 import matplotlib.patheffects as pe
 fig=plt.figure(figsize=(12,7.25),dpi=160,facecolor='#f8f7f4')
 ink='#102c43';grey='#365165'
 fig.text(.059,.92,'Two survey mosaics enclose a blank in the published sonar images',fontsize=17,color=ink,fontweight='bold')
 fig.text(.06,.873,'Australian-led search   /   Native 5 m products   /   34.5613° S, 93.2025° E',fontsize=11,color=grey)
 ax=fig.add_axes([.06,.146,.573,.67])
 x=np.arange(-2600,2600,4);y=np.arange(-1840,1840,4)
 u,v=back.transform(*np.meshgrid(x,y))
 p=pixel(u,v)
 colors=np.array([[20,39,53],[26,153,144],[101,132,179],[160,187,172],[171,124,78]])
 cats=((p[...,0]>0).astype(int)+2*(p[...,1]>0))
 cats[(p[...,2]>0)|(p[...,3]>0)]=4
 I=colors[cats]/255.
 texture=np.maximum(p[...,0],p[...,1])/255.
 I[cats>0]*=.67+.5*texture[cats>0,None]
 ax.imshow(I,origin='lower',extent=[-2.60,2.60,-1.84,1.84])
 shape=s.from_wkb(Path('component.wkb').read_bytes())
 ax.plot(*np.array(shape.exterior.xy)/1000,color='#fec474',linewidth=.9)
 ax.add_patch(Circle((0,0),1,fill=False,edgecolor='white',linewidth=1.3))
 ax.text(0,.05,'1 km',ha='center',color='white',fontsize=13,fontweight='bold');ax.text(0,-.15,'radius',ha='center',color='white',fontsize=10)
 ax.set_xlabel('East of center  (km)',fontsize=10,color=grey);ax.set_ylabel('North of center  (km)',fontsize=10,color=grey)
 ax.tick_params(labelsize=9,colors=grey)
 for z in ax.spines.values():z.set_visible(False)
 fig.text(.675,.755,'5.73 km²',fontsize=24,fontweight='bold',color=ink)
 fig.text(.675,.698,'of connected blank pixels',fontsize=12,color=grey)
 for i,(label,c)in enumerate(zip(['Blank','AUV','Deep Tow','AUV and Deep Tow','Other visible imagery'],colors)):
  fig.text(.675,.61-i*.047,'■',color=c/255,fontsize=14)
  fig.text(.702,.611-i*.047,label,color=grey,fontsize=10)
 fig.text(.675,.327,'The circle just fits.',fontsize=12,fontweight='bold',color=ink)
 fig.text(.675,.205,'The nearest visible pixel edge is\n1,026 m away. Later survey outlines\noverlap this area. Actual sensor\ncoverage remains unknown.',fontsize=10,color=grey,linespacing=1.45)
 fig.text(.06,.047,'Source   /   Geoscience Australia, MH370 Phase 2. Governments of Australia, Malaysia and the People’s Republic of China, 2018. CC BY 4.0.',fontsize=8.5,color=grey)
 fig.savefig('footprint.png',metadata={'Software':'Private study'})
if __name__=='__main__':pixel_bound();graphics()
