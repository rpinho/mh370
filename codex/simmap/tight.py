from refine import *
def score(pos,ep,base,tail,shift,step,cal,scale=1,synthetic=False):
 k,m,T,V,Q=base
 S,d,eps=vars(ep);theta,sign=orientations(step)
 width=np.array([int(w[1])if w[0]=='s'else np.inf for w in m])
 t=theta.ravel();s=sign.ravel()
 # centers weight 0.5 (degree 2) or 0.375 (degree 3)
 q=(Q[:,:,0]+3*Q[:,:,1]+3*Q[:,:,2]+Q[:,:,3])/8
 v=(V[:,:,0]+2*V[:,:,1]+V[:,:,2])/4
 a=np.repeat(q,len(t),axis=0);b=np.repeat(v,len(t),axis=0)
 aa=np.tile(t,len(k))[:,None];ss=np.tile(s,len(k))[:,None]
 qa=rotate(a,aa,ss);vb=rotate(b,aa,ss)
 bits=[]
 for i in range(2):
  u=norm(q[:,i,:2]);r=norm(Q[:,i,:,:2]-q[:,i,None,:2]).max(1)
  dh=abs(Q[:,i,:,2]-q[:,i,None,2]).max(1)+1
  angle=np.radians(step/2)
  dr=tail*(1+2.6*(u+100)/R)+12+u*(.01+angle)+r*1.01+3
  dvh=norm(V[:,i,:,:2]-v[:,i,None,:2]).max(1)+4*np.sqrt(2)/width+norm(v[:,i,:2])*(angle+np.deg2rad(.5))
  dvz=abs(V[:,i,:,2]-v[:,i,None,2]).max(1)+.3048/width
  ex,ny,h=qa[:,i].T
  ux,uy,_=g.fwd(*np.broadcast_arrays(*pos,np.degrees(np.arctan2(ex,ny)),np.hypot(ex,ny)))
  B,F,c=terms(ux,uy,h+shift,i,ep)
  F=(F+inner(c,vb[:,i])).reshape(len(k),-1)
  B=B.reshape(F.shape)
  cv=c[:,2].reshape(F.shape)
  ch=norm(c[:,:2]).reshape(F.shape)
  dv=(dr*(1+Z/R)+dh)/d
  kh=(3*dr*eps/d+(dh+dr*Z/R)/d+2.6*dr/R*eps)*uplink
  kz=uplink*(dv+dr/R)
  hf=(uplink*84*dv+kh*(norm(v[:,i,:2])+dvh)+kz*(abs(v[:,i,2])+dvz))[:,None]+cv*dvz[:,None]+ch*dvh[:,None]
  hb=(np.sqrt(1-((cv-kz[:,None])/uplink)**2)*dr[:,None]*(1+Z/R)+dh[:,None])*2e6/C
  bits.append([B-hb,B+hb,F-hf,F+hf])
 L,U,P,F=np.stack(bits,-1)
 if synthetic:return L,U,P,F
 l,h=timing(L,U,scale)
 return np.maximum(np.maximum(l[...,cal],-h[...,cal]),freq(P,F)).min(-1)
def refine(pos,ep,tail,shift,cal):
 bm,ok=necessary(pos,ep,tail,0,shift)
 base=subset(cells(ep),ok&(bm[:,cal]<=1))
 if not len(base[0]):return (999,0,0,0)
 for j,step in enumerate([6,3,2,1,.5,.25,.125]):
  z=np.concatenate([score(pos,ep,subset(base,slice(i,i+24)),tail,shift,step,cal)for i in range(0,len(base[0]),24)])
  keep=z<=0
  if not np.any(keep) or j==6:return z.min(),sum(keep),len(z),step
  base=split(subset(base,keep))
def run():
 for ep in ['hermite','linear']:
  for n,g,x,y in sites():
   if n not in ['N11838','N7166','B']:continue
   for shift in [0,-500,500]:
    print(ep,n,shift,*refine((x,y),ep,2000,shift,0),flush=True)
if __name__=='__main__':test();run()
