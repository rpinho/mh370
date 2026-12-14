from geometry import *
from sim import slopes,pairs
import zipfile
from scipy.signal import savgol_filter
G=9.80665
def proxy(x,y,k):
 if k==0:
  u,v=np.gradient(x),np.gradient(y)
  a,b=np.gradient(u),np.gradient(v)
 else:
  u,v=savgol_filter([x,y],k,2,deriv=1)
  a,b=savgol_filter([x,y],k,2,deriv=2)
 return (v*a-u*b)/np.hypot(u,v)/G,np.hypot(u,v)*3600/nm
def longest(ok):
 ix=np.where(np.diff(np.r_[False,ok,False]))[0]
 return max(ix[1::2]-ix[::2],default=0)
def synthetic():
 rng=np.random.default_rng(777)
 # x east, y north. Heading measured clockwise from north.
 T=np.arange(160)
 for g0 in [0,11,21]:
  n=4096
  v=rng.uniform(120,240,(n,1));a=rng.uniform(0,6.28,(n,1))
  w=G*np.tan(np.deg2rad(25))/v
  x=-v/w*np.cos(a+w*T);y=v/w*np.sin(a+w*T)
  r,_=proxy_mat(x,y,g0)
  assert (abs(r[:,43:137]-np.tan(np.deg2rad(25)))<.006).all()
  assert (proxy_mat(x[:,::-1],y[:,::-1],g0)[0][:,43:137]<-.35).all()
  assert abs(proxy_mat(x[:1],y[:1],g0)[0][0]-proxy(x[0],y[0],g0)[0]).max()<1e-10
 print('3 x 4096 clockwise and reversed turns')
def proxy_mat(x,y,k):
 if k==0:
  u,v=np.gradient(x,axis=1),np.gradient(y,axis=1)
  a,b=np.gradient(u,axis=1),np.gradient(v,axis=1)
 else:
  u,v=savgol_filter([x,y],k,2,deriv=1)
  a,b=savgol_filter([x,y],k,2,deriv=2)
 return (v*a-u*b)/np.hypot(u,v)/G,np.hypot(u,v)*3600/nm
def check():
 synthetic()
 z=zipfile.ZipFile('boeing.zip')
 out=[]
 for p in read('windows'):
  i,j=int(p['case']),int(p['sec'])
  t,x,y,h=np.loadtxt(z.open(f'Case {i:02}.csv'),delimiter=',',skiprows=1).T
  u,w=slopes(h,2)
  assert u[j-1]==j and w[j-1]==float(p['v1_fpm'])
  for k in [0,11,21]:
   r,V=proxy(x*nm,y*nm,k)
   support=len(t)-1-j-k//2 if k else len(t)-1-j-2
   a=r[j+43:j+support+1];b=a[:94]
   out.append(dict(case=i,sec=j,k=k,remaining=len(t)-1-j,kt=V[j],slope_min=min(w[j-1:]),reversed=int(min(w[j-1:])<0),at_31=w[j+30]if j+30<len(w)else '',available=support,hold_s=max(-1,len(b)-1),min_proxy=min(b,default=''),max_proxy=max(b,default=''),pos_samples=longest(a>0),right_samples=longest(a>.2),strong_samples=longest(a>.35)))
 save('proxy',out)
 a=read('checked')
 for i in [0,132]:
  q=a[i]
  print('model speed kt',i,round(np.hypot(float(q['east1']),float(q['north1']))*3600/nm,3))
 for k in [0,11,21]:
  r=[p for p in out if p['k']==k]
  print('smooth',k,'kt',round(min(p['kt']for p in r),2),round(max(p['kt']for p in r),2),'reversed',sum(p['reversed'] for p in r),'any cases',sorted(set(p['case'] for p in r if p['reversed'])))
  full=[p for p in r if p['hold_s']>=93]
  print('support',len(full),'cases',sorted(set(p['case']for p in full)), 'max sustained min',round(max(p['min_proxy']for p in full),3),'max continuous right samples',*[max(p[v] for p in r)for v in ['pos_samples','right_samples','strong_samples']])
if __name__=='__main__':check()
