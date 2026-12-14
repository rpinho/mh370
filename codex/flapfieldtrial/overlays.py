"""Exploratory second-pass audit of the two published model overlays and replica.
The cyan map icons are simulations deliberately excluded from real observations."""
from estimates import *
def overlays(q,k=70):
 m=(np.min(q[:,:,1:].astype(int),axis=2)-q[:,:,0])>k
 m[:,:350]=False;m[:45]=False;m[:,710:]=False;m[560:]=False
 a,n=label(m,np.ones((3,3)));pts=[]
 for j,(y,x)in enumerate(find_objects(a),1):
  yy,xx=np.where(a[y,x]==j)
  if len(xx)>5:pts.append((len(xx),x.start+xx.mean(),y.start+yy.mean()))
 assert len(pts)==2
 pts=np.array(sorted(pts,reverse=True))
 assert pts[0,0]>pts[1,0]+3
 return pts[:,1:]
def run():
 q=movie();p=extract(q);metres=scale(q[0])[2];t=np.arange(2,18)*150.
 def fit(p,t,j=1):
  v=slope(p,t)*metres
  obs=slope(real,t)*metres
  f,b=v[0]-v[j],v[2]-v[j]
  d=f-b
  mag=lambda v:np.linalg.norm(v)
  # predict total f given observed modelled b, model increment 0.1, and 20 degrees
  a=np.deg2rad(20)
  h=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])@b/mag(b)
  return np.array([mag(b),mag(f),mag(d),offset(b,d),offset(b,f),
   mag(f-(b+.1*h)),mag(f-(mag(b)+.1)*h),mag(v[0]-obs[0])])
 with open('overlays.csv','w') as file:
  w=csv.writer(file,lineterminator='\n')
  w.writerow(['threshold','frames','base_speed','total_speed','increment_magnitude','increment_angle','total_angle','increment_rotation_error','total_rotation_error','model_vs_genuine_error'])
  for th in [70,60,80,90]:
   sim=p.copy()
   sim[:,[0,2]]=np.array([overlays(z,th)for z in q[2:18]])
   for name,idx in [('2-17',slice(None)),('2-9',slice(0,8)),('10-17',slice(8,16))]:
    real=p[idx];res=fit(sim[idx],t[idx])
    assert 16<res[3]<23 and 8<res[4]<12 and res[5]<.3*res[6]
    assert .09<res[2]<.105
    for j in [3,4,5]:
     single=fit(sim[idx],t[idx],j);assert single[5]<single[6]
    w.writerow([th,name,*np.round(res,6)])
    if th==70:print('Simulation',name,res)
 # Matched windows, replica's black marker is resolved on only 12 epochs by the strict mask.
 ix=[i for i in range(2,18)if locate(q[i])['black']]
 assert ix==list(range(2,10))+list(range(13,17))
 j=np.array(ix)-2
 z=p[j].copy();z[:,0]=[locate(q[i])['black'][0][:2]for i in ix]
 assert np.max(np.linalg.norm(np.diff(z[:,0],axis=0),axis=1)/np.diff(j))<25
 for kind,u in [('Replica',z),('Genuine',p[j])]:
  print('Common subset',kind,diagnostics(u,t[j],metres)[:4])
if __name__=='__main__':run()
