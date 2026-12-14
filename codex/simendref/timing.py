from test import *
calibs=np.array([[18400,18380,63,43],[18422,18387,94,30]])
def lines(scale,cal):
 seq=[]
 for a,b,p,q in (calibs if cal=='both'else [calibs[0 if cal=='A'else 1]]):
  c=1/p**2;d=1/q**2
  seq.extend([[1,0,a-p*scale],[0,1,b-q*scale],[c/(c+d),d/(c+d),(a*c+b*d)/(c+d)-scale/np.sqrt(c+d)]])
 return np.array(seq)
def residual(P,ep,s,cal,D=55000):
 (q0,d0),(q1,d1)=P
 B=lines(s,cal);upper=[];rate=[]
 for t,(h,dist)in enumerate(P):
  # At the centroid, use exact ECEF timing at the smallest possible height.
  f=terms(*target,h,t,ep)[0]
  lo=bounds(ep,D,t)[2]/uplink
  r=np.sqrt(1-lo**2)*(1+Z/R)*2e6/C
  rate.append(r)
  upper.append(f+dist*r)
 m=np.array(upper).T@B[:,:2].T
 return ((B[:,2]-m)/(B[:,:2]@rate)).max(-1)
def synthetic():
 rng=np.random.default_rng(801)
 az=rng.uniform(-180,180,4096);r=rng.uniform(0,54999,len(az))
 x,y,_=g.fwd(np.full_like(r,target[0]),np.full_like(r,target[1]),az,r)
 h=rng.uniform(-503,13499,len(az))
 for ep in ['linear','hermite']:
  for t in [0,1]:
   diff=abs(terms(x,y,h,t,ep)[0]-terms(*target,h,t,ep)[0])
   lo=bounds(ep,55000,t)[2]/uplink
   top=r*np.sqrt(1-lo**2)*(1+Z/R)*2.e6/C
   assert np.all(diff<=top)
   wrong=np.sum(diff>top[rng.permutation(len(top))])
   print(ep,t,'timing ratio',round(np.max(diff/top),7),'rejected shifts',wrong)
   assert wrong>1100
   # Invert each timing along the planted azimuth for positive examples near the arc normal.
   a=rng.uniform(130,160,len(az))
   def test(d):
    xy=g.fwd(np.full_like(r,target[0]),np.full_like(r,target[1]),a,d)
    return terms(*xy[:2],h,t,ep)[0]
   goal=test(r)
   l=np.zeros(len(az));u=np.full_like(l,55000.)
   for i in range(32):
    c=(l+u)/2;good=test(c)<goal
    l[good]=c[good];u[~good]=c[~good]
   assert max(abs(r-c))<.0001
def run():
 synthetic()
 results=[];active=[]
 for k,p in data():
  for m in ['s1','s2','s4','pch','cub']:
   T,v0,v1,q0,q1=interval(p,m)
   q0m=norm(q0[...,:2]-p[-1,:2]).max(1)
   q1m=norm(q1[...,:2]-p[-1,:2]).max(1)
   for ep in ('linear','hermite'):
    coarse=gate(v0,v1,ep,235000,m)[0]
    if not np.any(coarse):continue
    assert max(q0m[coarse].max(),q1m[coarse].max())<30000
    # local certificate within 20 km tail plus 0.8 km disk
    for testname,mask in zip(['weak','both'],gate(v0,v1,ep,55000,m)):
     assert not np.any(mask&~coarse)
     if not mask.any():continue
     t=T[mask]
     for offset in [-500,0,500]:
      u0=q0[mask,:,2].min(1)+offset-1
      u1=q1[mask,:,2].min(1)+offset-1
      d0=q0m[mask]*1.01+812
      d1=q1m[mask]*1.01+812
      for scale in [1,2]:
       for cal in ['A','B','both']:
        loss=residual([(u0,d0),(u1,d1)],ep,scale,cal)
        idx=np.argmin(loss)
        results.append(dict(case=k,method=m,ep=ep,gate=testname,offset=offset,scale=scale,cal=cal,n=len(loss),tail_m=loss[idx],phase=t[idx,0],maxdisp=d0.max()-800,z0=u0[idx],z1=u1[idx],d0=d0[idx],d1=d1[idx],n0=sum(loss<=0),n2=sum(loss<=2000),n5=sum(loss<=5000),n10=sum(loss<=10000)))
        if ep=='hermite' and offset==0 and scale==1 and cal=='both'and m=='s2'and testname=='weak':
         active.extend(dict(case=k,start=l[0],end=l[-1],z0=a,z1=b,d0=c,d1=d,tail=e)for l,a,b,c,d,e in zip(t,u0,u1,d0,d1,loss))
 save('certificate',results);save('active',active)
 for scale in (1,2):
  for mode in ('weak','both'):
   for offset in (0,-500,500):
    sel=[r for r in results if r['scale']==scale and r['offset']==offset and r['gate']==mode]
    for cal in ['A','B','both']:
     row=[q for q in sel if q['cal']==cal]
     best=min(row,key=lambda x:x['tail_m'])
     print(scale,mode,offset,cal,'cases 3/4/5/6/10',*[round(min((q['tail_m']for q in row if q['case']==k),default=99999),1)for k in (3,4,5,6,10)],'minimum',best['case'],best['method'],best['ep'],best['phase'])
if __name__=='__main__':run()
