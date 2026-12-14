from extent import *
# At each angular sector the timing, frequency windows are nested with radius.
# Recompute both at each bisection threshold. Once rejected, larger lower
# bounds remain valid when subdividing. Do not use the early-stop cutoff here.
def one(n,x,y,case,ep):
 k,m,T,V,Q=cells(ep)
 r=float(read('clock')[case-1]['reference_s'])
 sub=subset(cells(ep),(k==case)&(T[:,0]<=r+60)&(T[:,2]>=r-60))
 # index across the four fixed timing requirements
 def need(base,step,extra):
  L,U,F,G=score((x,y),ep,base,extra+120,0,step,0,1,True)
  t=np.maximum(margins(L),-margins(U)).max(-1)
  f=freq(F,G)
  return np.stack([(np.maximum(z-lim,f).min(1)<=1.e-7) for z,lim in [(t[:,:,0],1),(t[:,:,1],1),(t.max(-1),1),(t.max(-1),2)]],1)
 lo=np.full(4,-1);hi=np.full(4,401)
 for step in [10,5,2,1,.5,.25]:
  def batch(meters):
   return np.concatenate([need(subset(sub,slice(i,i+16)),step,meters) for i in range(0,len(sub[0]),16)])
  good=batch(10000)
  lo=np.where(good.any(0),lo,400)
  if not good.any():break
  # prune only when all modes fail
  sub=subset(sub,good.any(1))
  if step==.25:
   for j in range(4):
    if lo[j]==400:continue
    hi[j]=400
    while hi[j]-lo[j]>1:
     mid=(lo[j]+hi[j])//2
     if batch(25*mid)[:,j].any():hi[j]=mid
     else:lo[j]=mid
   break
  sub=split(sub)
 return np.maximum(lo,0)*25,hi*25
def compare():
 w=[]
 for ep in ['hermite','linear']:
  for n,x,y in rows():
   if n not in (671,674,1357):continue
   for case in [4,10]:
    lo,hi=one(n,x,y,case,ep)
    print(ep,n,case,lo,hi,flush=True)
    for i,key in enumerate(['A','B','joint','double']):
     w.append(dict(ep=ep,id=n,case=case,cal=key,lower_m=lo[i],first_unresolved_m=hi[i]if hi[i]<=10000 else '-'))
 save('bisected',w)
if __name__=='__main__':compare()
