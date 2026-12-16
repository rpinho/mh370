from path import *
info=next(csv.DictReader(open('connector.csv')))
duration=float(info['seconds']);bearing=float(info['middle_course'])
def alt(ts,d,mode,course,ent):
 assert mode=='early'
 k=ts-start
 a=blend(ts,start,duration)[0]
 b=blend(ts,start+duration,354-2*duration)[0]
 c=blend(ts,link-duration,duration)[0]
 angle=285+(bearing-285)*a+(296-bearing)*c
 kt=516-18*(a*duration+b*(354-2*duration)+c*duration)/354
 # allow the last logged measurement before beginning the departure from this hypothesis
 w,v=blend(ts,link+15,420.)
 r=blend(ts,link+15,150.)[0]
 assert ent>link+435
 course=course-d['pre_track_deg']+angle+(d['pre_track_deg']-296)*r
 h=30.48*(295+(d['cruise_fl']-295)*w)
 vz=30.48*(d['cruise_fl']-295)*v
 return integrate(ts,h,d['cruise_mach'],vz,course,6.5770,96.3423,(kt,w))
if __name__=='__main__':
 from evaluate import batch
 z=batch('early',[.96])
 wr('linked',z)
 for q in z:
  if q['kind']=='refit'and q['fl']in (350.,380.,400.):
   print(q['tag'],*np.round([q[k]for k in ['fl','mach','rms26','later','call','peak7','polar500','polar','curve','bank','lat']],3))
