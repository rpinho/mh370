"""Descriptive ocean drifter audit. Run in this folder after fetch.py. Standard library only."""
from cohort import *
from statistics import median,quantiles
from itertools import combinations
import json
def dt(t): return datetime.datetime.fromisoformat(t.replace('Z','+00:00'))
def write(name,data):
 with open(name,'w',newline='') as f:
  w=csv.DictWriter(f,list(data[0]));w.writeheader();w.writerows(data)
def quant(xs):
 if len(xs)<2: return ('',round(xs[0],1) if xs else '','')
 return tuple(round(x,1) for x in quantiles(xs,n=4,method='inclusive'))
def stats(rows):
 x=[r['dx30_km'] for r in rows if r['d30']]
 n=len(x); w=sum(v<0 for v in x)
 q1,q2,q3=quant(x)
 return dict(n=len(rows),n30=n,west=w,frac_west=round(w/n,3) if n else '',p25=q1,p50=q2,p75=q3,n180=sum(r['d180'] for r in rows),n500=sum(r['d500'] for r in rows),REU500=sum(r['REU500'] for r in rows),WA500=sum(r['WA500'] for r in rows))
def analysis():
 month=list(rows('march.csv'))
 close=sorted(rows('near.csv'),key=lambda r:r[1])
 assert not any(t.startswith('2014-03') for _,t,_,_ in close)
 print('Local rows and IDs',len(close),len(set(i for i,t,p,s in close)))
 print('Nearest times around event', max([t for i,t,p,s in close if t<'2014-03']),min([t for i,t,p,s in close if t>'2014-03']))
 spans=[];visit={}
 for site,a in sites.items():
  dd,i,p,st=min((dist(a,p),i,p,st) for i,t,p,st in month)
  zs=sorted((d for d in (dist(p,a) for i,t,p,s in close if t.startswith('2014'))))
  print(site,'March 8 UTC 00 nearest',round(dd,1),i,p,st,'2014 nearest',round(zs[0],1))
  spans.append(dict(site=site,y=a[0],x=a[1],km_A=round(dist(a,sites['A']),2),date='2014-03-08T00:00Z',ID=i,km=round(dd,2),drogue=st,nearest_y=p[0],nearest_x=p[1],km_min2014=round(zs[0],2)))
  for i,t,p,s in close:
   d=dist(a,p)
   for rad in (50,125):
    if d<=rad:visit.setdefault((rad,site,i),(t,p,s))
 write('march_summary.csv',spans)
 del close
 byid=collections.defaultdict(list)
 for (r,s,i),v in visit.items():byid[i].append((r,s,*v))
 def profile(i,track):
  track=sorted(track)
  lookup={t:j for j,(t,p,s) in enumerate(track)}
  assert len(lookup)==len(track)
  events=[]
  for rad,site,t,p,s in byid[i]:
   j=lookup[t]
   assert track[j]==(t,p,s)
   days=[]
   for n in (30,180,500):
    k=j+n*4
    days.append(int(k<len(track) and dt(track[k][0])-dt(t)==datetime.timedelta(days=n)))
   d30,d180,d500=days
   dx=dy=''
   if d30:
    q=track[j+120][1]
    dx=6371*math.cos(math.radians(p[0]))*math.radians(q[1]-p[1])
    dy=6371*math.radians(q[0]-p[0])
   reu=wa=0
   if d500:
    win=track[j:j+2001]
    reu=int(any(dist(z,(-21.1,55.5))<=300 for _,z,_ in win))
    wa=int(any(-35<=z[0]<=-22 and 110<=z[1]<=116 for _,z,_ in win))
   events.append(dict(radius=rad,site=site,ID=i,time=t,split='historical' if t<'2018' else 'later',start_lat=p[0],start_lon=p[1],drogue=s,inseason=int(2<=int(t[5:7])<=4),d30=d30,d180=d180,d500=d500,dx30_km=round(dx,3) if dx!='' else '',dy30_km=round(dy,3) if dy!='' else '',REU500=reu,WA500=wa))
  return events
 events=[]
 for ix in [0,80,160]:
  tr=collections.defaultdict(list)
  for i,t,p,s in rows(f'tracks{ix}.csv'):tr[i].append((t,p,s))
  assert not (set(tr)-set(byid))
  for i,track in tr.items():events.extend(profile(i,track))
 assert len(visit)==len(events) and len(set((r['ID'],r['radius'],r['site']) for r in events))==len(visit)
 write('passes.csv',events)
 tab=[];over=[]
 for rad in (50,125):
  at=[r for r in events if r['radius']==rad]
  first={}
  for r in sorted(at,key=lambda r:(r['time'],dist((r['start_lat'],r['start_lon']),sites[r['site']]))):
   if r['site'] in ('A','W','SE'):first.setdefault(r['ID'],r['site'])
  for split in ('any','historical','later'):
   these=[r for r in at if split=='any' or r['split']==split]
   for a,b in combinations(sites,2):
    x,y=[{r['ID'] for r in these if r['site']==k} for k in (a,b)]
    over.append(dict(radius=rad,split=split,site1=a,site2=b,n1=len(x),n2=len(y),both=len(x&y),jaccard=round(len(x&y)/len(x|y),3) if x|y else ''))
   for site in sites:
    this=[r for r in these if r['site']==site]
    samples={'all':this,'season':[r for r in this if r['inseason']],'first':[r for r in this if first.get(r['ID'])==site]}
    for status in ('off','on','unknown'):
     samples[status]=[r for r in this if r['drogue']==status]
     samples[status+'_season']=[r for r in samples[status] if r['inseason']]
    for label,sub in samples.items():
     if label=='first' and site not in ('A','W','SE'):continue
     tab.append(dict(radius=rad,split=split,site=site,filter=label,**stats(sub)))
 write('summary.csv',tab);write('overlap.csv',over)
if __name__=='__main__':analysis()
