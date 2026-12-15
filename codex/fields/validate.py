from revisit import *
from repeat import unique
from figures import *
from sweep import rectangles
def run():
 contacts.update(dict(selected()))
 rs=[raster(i) for i in (0,2)]
 rows=[];pairs=[]
 dat={n:(z,X,Y,lon,lat) for n,z,X,Y,lon,lat in rectangles()}
 for name,(x,y,a) in selected():
  label=name.split('_')[0]
  z,X,Y,lon,lat=dat[label]
  X=X-X[np.argmin(abs(lon-x))];Y=Y-Y[np.argmin(abs(lat-y))]
  dt=z,z>0,X,Y
  for r in rs:
   secondary=crop(name,r)
   a,ok,u,v=secondary;d=np.hypot(u,v[:,None])
   row=dict(name=name,lon=x,lat=y,sensor=layers[r.i],support100=round(float(ok[d<100].mean()),3),support250=round(float(ok[d<250].mean()),3),center=int(a[280,280]),dt='',other='',paired15='',paired30='',paired50='')
   if row['support100']>=.95:
    p=scores(*dt,4)[1];p=p[np.linalg.norm(p,axis=1)<=100]
    # DHJ used only as a visual check. Polarity comparison is for AUV.
    if r.i==0:
     q=scores(*secondary,4)[1];q=q[np.linalg.norm(q,axis=1)<=100]
     row.update(dt=len(p),other=len(q),paired15=unique(p,q,15),paired30=unique(p,q,30),paired50=unique(p,q,50))
    pairs.append((name,dt,secondary,layers[r.i]))
   rows.append(row)
 save('validation',rows)
 print('pairs',[(p[0],p[-1]) for p in pairs])
 n=(len(pairs)+1)//2
 if not n:return
 fig,axes=plt.subplots(n,4,figsize=(11,2.9*n+1),dpi=115,squeeze=False)
 fig.subplots_adjust(left=.04,right=.96,bottom=.28/(2.9*n+1),top=1-.9/(2.9*n+1),hspace=.2,wspace=.04)
 for j,(name,dt,other,layer) in enumerate(pairs):
  a,b=list(axes.flat)[2*j:2*j+2]
  draw(a,dt,r=300,ring=True);draw(b,other,r=300,ring=True)
  a.set_title(name.replace('_','  ')+'   DT',fontsize=10)
  b.set_title(layer,fontsize=10)
 for ax in list(axes.flat)[2*len(pairs):]:ax.set_axis_off()
 fig.text(.05,1-.24/(2.9*n+1),'Local peaks revisited on a second platform',fontsize=16,weight='bold',color='#153b4a')
 fig.text(.05,1-.48/(2.9*n+1),'Matched positions in native mosaics. Each dashed ring is 100 m from center. Cyan bar, 100 m.',fontsize=10)
 fig.text(.05,.08/(2.9*n+1),'North up. Blue marks no positive display value. GA / AusSeabed, 2018, CC BY 4.0.',fontsize=9)
 fig.savefig('validation.png')
if __name__=='__main__':run()
