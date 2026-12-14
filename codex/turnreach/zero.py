from witness import *
def test(earth,u,m):
 z=narrow(D,u,76,m/60,0)
 proven=set(int(r['row'])for r in csv.DictReader(open('fix_witness.csv')) if r['earth']==earth and int(r['slow_min'])==(30 if m else 0))
 unclear=[(i,a,b,timed(D,i,a,b,u,m/60,76,0))for i,a,b,_ in z if i not in proven]
 unclear=[r for r in unclear if r[3]>=0]
 upper=len(proven)+len(set(r[0]for r in unclear))
 best={}
 for i,a,b,v in sorted(unclear,key=lambda r:-r[3]):
  if i in proven:continue
  r=construct(i,a,b,u,m/60,76,0)
  if r and r['spare_km']>=0:proven.add(i);best[i]=r
 assert len(proven)==upper
 print(earth,u,m,len(proven),upper,'unclear',sorted(set(r[0]for r in unclear)-proven))
 return [dict(earth=earth,**r)for r in best.values()],dict(earth=earth,ship_kmh=u,handling_min=m,life=76,overhead_h=0,lower=len(proven),upper=upper)
if __name__=='__main__':
 extra=[];z=[]
 for earth,audit.g in [('WGS84',Geod(ellps='WGS84')),('sphere',Geod(a=6371008.8,f=0))]:
  D=audit.dist(q[:,None],p)
  for u in [10*1.852,12.2*1.852,17*1.852,50]:
   for m in [0,5,10,15,20,25,30]:
    a,b=test(earth,u,m);extra.extend(a);z.append(b)
 write('extra',extra);write('zero',z)
