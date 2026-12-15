"""FE0086. Stress testing terrain matching, lattice phase and circular windows."""
from regional import *
from figures import *
def run():
 for name,z,X,Y,lon,lat in rectangles():
  if name=='FE0086':break
 a,b,_=contacts[name]
 ex=X[1]/(lon[1]-lon[0]);ey=Y[1]/(lat[1]-lat[0]);X=(lon-a)*ex;Y=(lat-b)*ey
 with np.load(name+'_grid.npz') as f:lx,ly,h=(f['lon']-a)*ex,(f['lat']-b)*ey,f['z']
 loc=np.array([(u,v) for u in 30*np.arange(-200,201) for v in 30*np.arange(-200,201) if X.min()+300<u<X.max()-300 and Y.min()+300<v<Y.max()-300],dtype=float)
 near=cKDTree(np.column_stack((lx.ravel(),ly.ravel()))).query_ball_point(loc,300)
 relief=np.array([np.ptp(h.ravel()[q]) for q in near])
 good=np.linalg.norm(loc,axis=1)>500
 rows=[]
 for t in [3.,4.,5.]:
  p,d,_,s=scores(z,z>0,X,Y,t)
  for rad in (80,100,125,150,200,250):
   num=cKDTree(d).query_ball_point(loc,rad,return_length=True)
   n=num[(loc==0).all(axis=1)].item()
   for cap in (6,10,15,25,50,1000):
    k=(relief<=cap)&good
    order=np.argmax(np.where(k,num,-1))
    rows.append(dict(threshold=t,radius=rad,cap=cap,ref=n,N=k.sum(),GE=(k&(num>=n)).sum(),maximum=num[order],east=loc[order,0],north=loc[order,1]))
   if t==4 and rad==100:
    k=(relief<=10)&good
    arr=np.flatnonzero(k)
    for j in arr[np.argsort(-num[arr])[:4]]:print(loc[j],num[j],relief[j])
    best=[];bestxy=[]
    for j in arr[np.argsort(-num[arr],kind='stable')]:
     if any(np.linalg.norm(loc[j]-c)<350 for c in bestxy):continue
     best.append((loc[j],num[j],relief[j]));bestxy.append(loc[j])
     if len(best)==5:break
    fig,axes=plt.subplots(2,3,figsize=(11,8.6),dpi=115)
    fig.subplots_adjust(left=.02,right=.98,bottom=.065,top=.86,hspace=.18,wspace=.02)
    for i,((x,y),count,rel) in enumerate([(np.array([0,0]),n,relief[(loc==0).all(axis=1)].item()),*best]):
     ax=axes.flat[i]
     draw(ax,(z,z>0,X,Y),x,y,r=220,ring=True,stretch=(60,245))
     angle='FE0086' if i==0 else f'E{x:+.0f}  N{y:+.0f}'
     ax.set_title(f'{angle}   /   {count} peaks, {rel:.1f} m',fontsize=10)
    fig.text(.04,.943,'FE0086 and five flat-terrain comparison windows',fontsize=18,weight='bold',color='#153b4a')
    fig.text(.04,.903,'Labels give offsets in metres, dark peaks inside 100 m and relief within 300 m. Cyan bar, 100 m.',fontsize=10.5)
    fig.text(.04,.026,'North up. Deep Tow visualization, fixed stretch 60–245. Phase 1 relief. GA / AusSeabed, CC BY 4.0.',fontsize=10)
    fig.savefig('flat.png')
 save('flat',rows)
if __name__=='__main__':run()
