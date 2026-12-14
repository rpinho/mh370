from bound import *
def main():
 outs=[]
 for m in ('s1','s2','s4','cub','pch'):
  arr=base(m)
  for n,x,y in rows():
   if n not in (671,674,1357):continue
   for ep in ('linear','hermite'):
    grid=tiles(m);grid[:,1]+=np.where(grid[:,1]>=360,720,0)
    h=10000.;step=30.
    limit=1e10
    for l in range(6):
     score=np.concatenate([evalbox((x,y),ep,arr,m,grid[i:i+8000],h,step) for i in range(0,len(grid),8000)])
     j=score.argmax()
     a,b,c,d=grid[j];t=arr[0][int(a)]
     top=score.max();limit=min(limit,top)
     floor=min(131.94,top)
     keep=score>=floor
     # if refining a survivor we must preserve discarded bounds
     outs.append(dict(site=n,ep=ep,method=m,level=l,halfwidth=h,step=step,boxes=len(grid),maximum=top,cumulative=max(limit,discarded) if l else top,left=sum(score>=132),near=sum(keep),t0=t[0],t1=t[-1],theta=b%360,reflection=int(b>=720),dx=c,dy=d))
     if top<131.94 or l==5 or keep.sum()>40000:break
     discarded=max(discarded if l else -np.inf,score[~keep].max(initial=-np.inf))
     grid=divide(grid[keep],h,step);h/=2;step/=3
    print(n,ep,m,l,outs[-1]['cumulative'],len(grid),flush=True)
 save('sectors',outs)
if __name__=='__main__':main()
