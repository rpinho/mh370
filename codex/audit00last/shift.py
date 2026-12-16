"""Scan the whole mechanical subset even if unshifted timing would fail."""
from link import *
def check():
 a=read('earlier')
 bounds=[q for q in a if q['id']==433 and q['height'] in ('R1','R2')and q['form']=='pair' and q['tau']==40]
 low=max(q['early_late_lo_us'] for q in bounds);high=min(q['early_late_hi_us'] for q in bounds)
 out=[]
 for q in read('drag_grid'):
  s=next(r for r in read('exhaust')if r['id']==433 and r['w']==q['w'])|dict(mass=174900.,drag=q['drag'])
  z=batch(s,dt=.5)
  every=[offsets(dict(b0=z['b0'][j],b1=z['b1'][j]))for j in range(len(z['b0']))]
  mask=np.array([max(l,low)<=min(h,high)for l,h in every])&(z['kin']==1)
  steady=mask&(z['freq']<=.5);paired=mask&(z['half']==1)
  out.append(dict(drag=q['drag'],w=q['w'],kin=sum(z['kin']),time=sum(mask),steady=sum(steady),startup=sum(paired),missed=sum((steady|paired)&(z['lim']>.5))))
  print(out[-1],flush=True)
 wr('shift',out)
if __name__=='__main__':check()
