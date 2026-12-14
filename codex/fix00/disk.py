from timing import *
def run():
 data=np.load('fixes.npz');t,p=data['times'],data['xy']
 assert len(t)==385
 duration=(t[-1]-t)/3600
 a,b=(coords()[k] for k in ['A','12062'])
 first,second,ab=distances(p,a,b,geo)
 v=np.r_[np.inf,geo.inv(*p[:-1].T,*p[1:].T)[2]/926]
 for cap in (999,3):
  for name,A,B in [('A',first,second),('12062',second,first)]:
   ok=(duration<=65)&(duration>15)&(v<=cap)
   budget=np.where(ok,(duration-15)*3.665-A-ab,-np.inf)
   src=budget.argmax();radius=budget[src]
   km=(B[-2]-radius)*1.852
   print('first',name,'launch cap',cap,dt.datetime.fromtimestamp(t[src],dt.timezone.utc), 'radius km, approach km, min pickup kt, signed spare km',np.round([radius*1.852,km,km/.926,(radius-B[-1])*1.852],5))
if __name__=='__main__':run()
