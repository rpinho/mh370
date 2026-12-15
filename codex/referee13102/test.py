from force import *
from controls import controls
import csv
def run():
 controls()
 z=np.load('locked.npz')
 out=[]
 for mode in ['still','ERA5','R1','R2']:
  tab=z['tab']
  x,y,air,wind=path(z,mode,tab)
  t,h=tab.T[:2]
  for span in [1,4]:
   idx=np.unique(np.r_[np.arange(0,len(t),span),len(t)-1,*[np.argmin(abs(t-epoch))for epoch in [-120.,0.,8.027]]])
   step=np.diff(t[idx]);va=mid(air[idx]);H=mid(h[idx])
   midt=mid(t[idx]);a=np.diff((air+wind)[idx],axis=0)/step[:,None]
   T,L,C,D,q=balance(a,va,H)
   W=dot(va,np.diff(wind[idx],axis=0))/G
   speed=np.linalg.norm(va,axis=1)
   dragLoss=D*step*speed
   E=h+dot(air,air)/(2*G)
   work=T*step*speed
   closure=np.diff(E[idx])+dragLoss+W-work
   assert abs(closure.sum())<.25
   for start,end in [(-510,-120),(-120,0),(0,8.027),(8.027,25.027),(25.027,210.),(0,210.),(-120,210.)]:
    hit=(midt>=start)&(midt<end)
    avg=lambda v:np.average(v[hit],weights=step[hit])
    a0=idx[np.where(hit)[0][0]]
    out.append([mode,span,start,end,*[round(float(v),6)for v in (x[a0],y[a0],h[a0],max(L[hit]),max(C[hit]),min(T[hit]),max(T[hit]),M*G/1000*avg(abs(T)),max(abs(T[hit]))*M*G/1000,sum(W[hit]),sum(dragLoss[hit]),sum(work[hit]),sum(closure[hit]),avg(abs(T)/q))]])
 with open('budget.csv','w')as f:
  w=csv.writer(f);w.writerow('wind stride start end x y h nmax clmax min_T_W max_T_W mean_abs_kN peak_abs_kN shear_m drag_m work_m residual_m mean_abs_cd'.split());w.writerows(out)
if __name__=='__main__':run()
