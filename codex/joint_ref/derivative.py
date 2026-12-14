from radio import *
def analytic_check():
 # Check phase derivative against direct weighted relative velocities, with and without altitude motion.
 seen=list(csv.DictReader(open('residuals.csv')))
 for r in rows('results'):
  if (r['mode'],r['n'],r['lat'])!=('ray','960','-37.75'):continue
  prod=r['w'];key=prod+'_'+r['kind']
  subset=[a for a in seen if a['case']==key]
  t=np.array([float(a['utc_s'])for a in subset])
  pos=position(r,weather(prod),16384)
  afc=np.r_[-1,-1,-18,-29,-38,[-33]*29]
  def direct(t,afc):
   eps=.2
   p,q,h=pos(t)
   sat=ephem(t);v=ephem(t,1)
   n=(p-q)/h[:,None]
   w=(pos(t+eps)[0]-pos(t-eps)[0])/(2*eps)
   scalar=lambda a,b:np.sum(a*b,axis=1)
   projection=lambda ray,vel:scalar(ray,vel)/norm(ray)
   up=scalar(n,w)
   horiz=w-up[:,None]*n
   val=150+afc+(1646652500*(projection(sat-p,w-v)-projection(ideal-q,horiz))-3615152500*projection(sat-perth,v))/299792458.
   return val,up,h
  y,up,h=direct(t,afc)
  expected=compute(pos,t,afc)[1]
  assert max(abs(y-expected))<1e-4
  # Idle descent starts at zero imposed air path angle. Evaluate the upstream vertical rate at cutoff.
  val,u,z=direct(np.array([19169.416-120]),np.array([-38]))
  a=np.array([float(x['freq_hz'])for x in subset])
  assert (a[:5]+7).min()<0 and (a[5:]-7).max()>0
  print(key,'derivative error',round(float(max(abs(y-expected))),7),'slope before cutoff',round(float(u[0]),5),'height',round(float(z[0]),2),'RMS selected',round(float(np.sqrt(np.mean(np.r_[a[:5],a[-1]]**2))),4))
if __name__=='__main__':analytic_check()
