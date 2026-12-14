from bounds import *
# Bound any differentiable path matching positions with a bound on vector acceleration
# in the simulator's local coordinates. A is not derived from the samples.
def hidden():
 c=constants('spline',500);rows=[]
 for i,p in dataset():
  speed=np.diff(p,axis=0)
  for dt in (8,9):
   v=speed[:-dt];u=speed[dt:]
   # t is a fractional second. Matching u is in interval i+8 for t in [0,0.973]
   # or i+9 for t in [0.973,1]. Relax endpoint uncertainties by max A/2 each.
   # The earliest phase only increases remaining time, so is safe for exclusion.
   lo=0 if dt==8 else 9-lag
   rem=len(p)-1-np.arange(len(v))-lag-lo
   L,H=envelope(v-u,u,c)
   independent=H+c['hor']*(norm(v[:,:2])+norm(u[:,:2])-norm((v-u)[:,:2]))
   # Lower-bound necessary max acceleration using Lipschitz envelope.
   factor=np.hypot(c['hi'],c['hor'])+np.hypot(c['dz'],c['dh'])/2
   for cutoff in (0,496.75):
    ok=rem>=cutoff
    if not ok.any():continue
    for vert,plan in [(0.,0.),(.1524,2.)]:
     margin=(2*c['hi']+c['dz'])*2*vert+(2*c['hor']+c['dh'])*2*plan*np.sqrt(2)
     high=H[ok].max()+margin
     rows.append(dict(case=i,gap=dt,min_remaining=cutoff,rounding=int(plan>0),step_peak=round(high,6),untied_peak=round(independent[ok].max()+margin,6),**{'accel_'+str(d):round(max(0,(d-high)/factor),6)for d in (132,152,184)}))
 save('hidden',rows)
 for rounding in (0,1):
  for group in ('long','low'):
   z=[r for r in rows if r['rounding']==rounding and ((r['min_remaining']>0)if group=='long'else (r['min_remaining']==0 and r['case']in [1,2,7,8,9]))]
   print(group,rounding,'step,untied',max(r['step_peak']for r in z),max(r['untied_peak']for r in z),'minimum required acceleration for 132,152,184 Hz',*[min(r['accel_'+str(j)]for r in z)for j in (132,152,184)])
if __name__=='__main__':hidden()
