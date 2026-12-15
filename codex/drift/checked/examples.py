"""After inspecting main results, challenge apparent arrival contrast with the same tracks."""
from test import *
def main():
 selected=('64052','300234066023030')
 tracks={s:[] for s in selected}
 for j in (0,80,160):
  for i,t,p,st in rows('tracks%d.csv'%j):
   if i in tracks:tracks[i].append((t,p,st))
 rec=[]
 for i,track in tracks.items():
  track.sort()
  anchor=next(j for j,(t,p,s) in enumerate(track) if any(dist(sites[k],p)<=50 for k in ('A','W','SE')))
  after=[(t,p,dist(p,(-21.1,55.5))) for t,p,s in track[anchor:]]
  best=min(after,key=lambda a:a[2])
  print('ID',i,'nearest',best)
  for k,a in sites.items():
   visit=[(t,p,dist(p,a)) for t,p,d in after if dist(p,a)<=50]
   if not visit: continue
   t,p,d=visit[0]
   def eta(r):
    v=next((t2 for t2,p2,d2 in after if t2>=t and d2<=r),None)
    return (dt(v)-dt(t)).total_seconds()/86400 if v else ''
   bestsite=min(visit,key=lambda a:a[2])
   rec.append(dict(ID=i,site=k,first50km=t,lat=p[0],lon=p[1],closest_site_km=round(bestsite[2],2),closest_site_time=bestsite[0],days_400km=eta(400),days_300km=eta(300),days_200km=eta(200),days_100km=eta(100),closest_REU_km=round(best[2],2),closest_REU_time=best[0]))
 write('examples.csv',rec)
if __name__=='__main__':main()
