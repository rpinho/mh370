from level import *
def run():
 rows=[]
 for ep in ('spline','linear'):
  c=constants(ep,500)
  for i,p in dataset():
   # Any t in [8.027, last-496.75] is interior to the 1 s centered secants.
   tmax=len(p)-1-496.75
   if tmax<lag:continue
   z=np.arange(len(p)-1)+.5;u=np.diff(p,axis=0)
   t=np.r_[lag,z[(z>lag)&(z<tmax)],tmax]
   f=lower(interp(z,u,t),ep)
   factor=np.hypot(c['hor'],c['hi']+c['dz'])
   for rnd in (0,1):
    pen=rnd*(c['hor']*4*np.sqrt(2)+(c['hi']+c['dz'])*.3048)
    margin=f.min()-pen+2-28
    # one second secant average gives J/24 plus J/8 on linear interpolation
    rows.append(dict(ephem=ep,case=i,rounding=rnd,margin_Hz=round(margin,6),minimum_jerk=round(6*margin/factor,6)))
 save('jerk',rows)
 print('minimum Hz and local jerk m/s^3',min(r['margin_Hz']for r in rows),min(r['minimum_jerk']for r in rows))
if __name__=='__main__':run()
