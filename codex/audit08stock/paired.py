from report import *
from itertools import product
def distance(x,y):
 return e.g.inv(x['lon_at_stop'],x['lat_at_stop'],y['lon_at_stop'],y['lat_at_stop'])[2]/1000
def main():
 a,b=load('fresh'),load('bridge')
 assert len(a)==len(b)==455
 for i,(x,y) in enumerate(zip(a,b)):
  assert i==x['id']==y['id'] and (x['mach'],x['fl'])==(y['mach'],y['fl'])
 assert all(x['ok']for x in a+b)
 warm=load('warm');w=[]
 for tau in [40,54.2,70]:
  for key in ['full','all4','intersect']:
   series=[r for r in warm if r['tau']==tau and other(b[int(r['id'])])[key]]
   w.append(dict(tau=tau,screen=key,n=len(series),**{'pass'+str(k):sum(r['standard_warm_max']<=k for r in series)for k in [5,7,12]}))
 wr('warm_counts',w)
 pair=[]
 for name,cond in [('matched','all4'),('each_tighter','intersect')]:
  for x,y in product(a,b):
   if name=='matched' and x['id']!=y['id']:continue
   if not other(x)[cond] or not other(y)[cond]:continue
   pair.append(dict(comparison=name,primary=x['id'],bridge=y['id'],primary_mach=x['mach'],bridge_mach=y['mach'],km=distance(x,y),fuel_difference_kg=y['req']-x['req'],turn_difference_s=y['turn']-x['turn']))
  z=[r for r in pair if r['comparison']==name]
  print(name,len(z),*[np.round(np.percentile([r[k]for r in z],[0,50,100]),2) for k in ['km','fuel_difference_kg','turn_difference_s']])
 wr('pairs',pair)
 for name,d in [('primary',a),('bridge',b)]:
  z=[x for x in d if other(x)['full']]
  rates=[abs(x['fl']*100-(35000 if name=='primary' else 29500))*1.5*60/(300 if name=='primary' else 420) for x in z]
  print(name,'peak fpm',max(rates),'max within all 4 km',max(distance(x,y)for x,y in product(z,z)if other(x)['all4']and other(y)['all4']))
if __name__=='__main__':main()
