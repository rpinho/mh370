from get import *
def extra():
 paths={}
 for r in source('traj'):
  z=[r[k] for k in ('latitude_min','latitude_max','longitude_min','longitude_max')]
  if not all(z):
   if r["date_update"]>= "20140307":paths.setdefault(r["file"].split("/")[1],[]).append(r["file"])
   continue
  a,b,c,d=map(float,z)
  if a<=-30.95 and b>=-40.2 and c<=98.3 and d>=86.2 and r['date_update']>='20140307':
   paths.setdefault(r['file'].split('/')[1],[]).append(r['file'])
 bounds={k:['9','0'] for k in paths};near={}
 for r in source('prof'):
  id=r['file'].split('/')[1];t=r['date']
  if id not in paths or not t:continue
  limits=bounds[id];limits[0]=min(limits[0],t);limits[1]=max(limits[1],t)
  if '20140201'<=t<'20140501' and r['longitude']and r['latitude']:near[id]=min(near.get(id,99999),dist(r['longitude'],r['latitude']))
 active={k:a for k,a in paths.items() if (bounds[k][0]<'20140501'and bounds[k][1]>='20140201') or bounds[k]==['9','0']}
 print(len(paths),len(active),sum(len(v)for v in active.values()),sum(v==['9','0'] for v in bounds.values()))
 print([sum(near.get(k,9e4)<t for k in active)for t in (850,1200,2000,5000,90000)])
 return active
if __name__=='__main__':
 active=extra()
 paths=sorted(x for group in active.values()for x in group)
 Path('coverage.txt').write_text(''.join(x+'\n' for x in paths))
 with cf.ThreadPoolExecutor(3)as pool:
  jobs={pool.submit(download,x):x for x in paths}
  for i,f in enumerate(cf.as_completed(jobs)):
   if f.exception():print(jobs[f],f.exception())
   if i%50==0:print(i)
