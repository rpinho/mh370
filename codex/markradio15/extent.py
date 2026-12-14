from radio import *
def scan(x,y,case,ep):
 k,m,T,V,Q=cells(ep)
 r=float(read('clock')[case-1]['reference_s'])
 loc=(k==case)&(T[:,0]<=r+60)&(T[:,2]>=r-60)
 base=subset(cells(ep),loc)
 modes=[('A',0,1),('B',1,1),('joint',2,1),('double',2,2)]
 def limits(b,step):
  # For any offset < 10120, frequency interval encloses the smaller offsets.
  # Timing: width = c*dr*sqrt(1-(cv-kz(dr))^2/uplink^2)+d.
  # Upper bound from max dr endpoint: retain max slope factor for every dr.
  k,m,T,V,Q=b
  L,U,F,G=score((x,y),ep,b,10120,0,step,0,1,True)
  motion=freq(F,G)<=0
  q=(Q[:,:,0]+3*Q[:,:,1]+3*Q[:,:,2]+Q[:,:,3])/8
  u=norm(q[...,:2]);r=norm(Q[...,:2]-q[:,:,None,:2]).max(-1)
  alpha=1+2.6*(u+100)/R
  fixed=12+u*(.01+np.radians(step/2))+r*1.01+3
  dh=abs(Q[...,2]-q[:,:,None,2]).max(-1)+1
  mid=(U+L)/2;half=(U-L)/2
  c=dh[:,None,:]*2e6/C
  slope=(half-c)/(fixed+10120*alpha)[:,None,:]
  assert slope.min()>0
  def ok(d):
   half=c+slope*(fixed[:,None,:]+alpha[:,None,:]*d)
   z=np.maximum(margins(mid-half),-margins(mid+half)).max(-1)
   return np.stack([motion&((z.max(-1) if j==2 else z[...,j])<=width+1e-7) for _,j,width in modes],2)
  test=ok(10120)
  row=np.nonzero(motion.any(1))[0]
  if not len(row):return np.full((len(k),4),np.inf)
  # Weighted and single observation requirements are linear in d.
  init=c+slope*fixed[:,None,:]
  left=margins(mid-init);right=-margins(mid+init)
  rate=(left-margins(mid-init-1000*slope*alpha[:,None,:]))/1000
  assert (rate>0).all()
  minima=[]
  for _,j,width in modes:
   h=(np.maximum(left,right)-width-1e-7)/rate
   h=h.max((-1,-2)) if j==2 else h[...,j,:].max(-1)
   minima.append(np.min(np.where(motion,h,np.inf),axis=1))
  ds=np.maximum(0,np.stack(minima,axis=1))
  assert np.array_equal(ds<=10120,test.any(1))
  return np.where(ds<=10120,ds,np.inf)
 low=np.zeros((len(base[0]),4))
 for step in [10,5,2,1,.5]:
  if not len(low):break
  best=np.full(4,np.inf)
  for i in range(0,len(low),24):
   idx=slice(i,i+24)
   low[idx]=np.maximum(low[idx],limits(subset(base,idx),step))
  best=low.min(0)
  if step==.5:break
  keep=(low<np.inf).any(1)
  base=split(subset(base,keep));low=np.tile(low[keep],(2,1))
 # lower threshold on free translation, allowing separately for 120 m center displacement
 return [(name, 10000 if not np.isfinite(d) else max(0,25*np.floor((d-120)/25)),not np.isfinite(d))for (name,_,_),d in zip(modes,best)]
def run():
 out=[]
 P=dict(data())
 for ep in ['linear','hermite']:
  k,m,T,V,Q=cells(ep)
  ref=np.array([0]+[float(r['reference_s'])for r in read('clock')])
  assert set(k[(T[:,0]<=ref[k]+60)&(T[:,2]>=ref[k]-60)])=={4,10}
  for n,x,y in rows():
   if n not in (671,674,1357):continue
   for case in [4,10]:
    p=P[case];alt=p[-1,2];maxd=350*(alt+1)/20
    d=scan(x,y,case,ep)
    print(ep,n,case,d,flush=True)
    for name,lower,beyond in d:
     out.append(dict(ep=ep,id=n,case=case,cal=name,min_free_m=lower,over_cap=beyond,alt_m=alt,speed_limit_m=maxd,excluded=lower>maxd,vertical1=p[-1,2]-p[-2,2],vertical3=(alt-p[-4,2])/3))
 save('extent',out)
if __name__=='__main__':run()
