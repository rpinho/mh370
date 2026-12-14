from stress import *
a,q,o,f,r,v=ship();axes,g=model();p=predict(axes,g,q)['primary']
l=a['local']==1;ok=np.isfinite(p).all(axis=1);u=~l&ok;z=l&ok
shipv=v[:,None]*f;t=q[:,0]*1440;ang=np.rad2deg(np.arctan2(*f.T))
X=shipv-p;err=o-p;K=1-complex(*coeff(X[u],err[u]))
adj=o-transfer(shipv-o,[np.real(1/K)-1,np.imag(1/K)])-p
def jump(t0,mask):
 pre=mask&(t>=t0-20)&(t<t0);post=mask&(t>=t0+12)&(t<t0+32)
 if min(pre.sum(),post.sum())<5:return None
 delta=lambda x:mean(x[post])-mean(x[pre])
 sep=Geod(ellps='WGS84').inv(*mean(q[pre])[3:1:-1],*mean(q[post])[3:1:-1])[2]/1000
 return np.array([delta(ang),sep,delta(t),norm(delta(err)),norm(delta(adj))])
obs=jump(day('2014-12-03T09:30Z')*1440,z)
print('turn delta course,km,min,raw,adjusted',obs)
for k,mask in [('local',z),('rest',u)]:
 arr=np.array([j for t0 in np.arange(np.ceil(t[mask].min())+20,np.floor(t[mask].max())-32,2) if (j:=jump(t0,mask)) is not None and abs(j[0])<5])
 print(k,'overlapping straight comparisons',len(arr),'50/90/95/max',np.percentile(arr[:,[1,3,4]],[50,90,95,100],axis=0),'adjusted jump >=turn',sum(arr[:,4]>=obs[4]))
