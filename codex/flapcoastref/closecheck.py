from metrics import *
h,s,a,b,urls=fetchall()
sh=shores();coast(h,sh);coast(s,sh)
with open('hourly.csv','w')as fp:
 w=csv.writer(fp,lineterminator='\n')
 w.writerow(['ID','utc','lon','lat','drogue','tracking','reported_gap','R_km','M_km'])
 for (i,t),r in sorted(h.items()):w.writerow([i,stampstr(t),r['x'],r['y'],r['status'],r['location'],r['gap'],round(r['R'],6),round(r['M'],6)])
raw=limit(load('6hour'))
with open('six.csv','w')as fp:
 w=csv.writer(fp,lineterminator='\n');w.writerow(['ID','utc','lon','lat','drogue','drogue_lost_date','R_km','M_km'])
 for (i,t),r in sorted(s.items()):w.writerow([i,stampstr(t),r['x'],r['y'],r['status'],raw[i,t]['drogue_lost_date'],round(r['R'],6),round(r['M'],6)])
with open('sensitivity.csv','w')as fp:
 w=csv.writer(fp,lineterminator='\n')
 w.writerow(['island','sample','id','utc','km'])
 for k in sh:
  for sample,table in [('hourly',h),('six',s)]+[('phase'+str(p),{j:r for j,r in h.items() if j[1]%6==p})for p in range(6)]:
   d,i,t=min((r[k],i,t)for (i,t),r in table.items())
   assert i==133651
   w.writerow([k,sample,i,stampstr(t),round(d,5)])
  print('Counts',k)
  for d in [5,6,10,15,20,25,30,35,50]:
   def counts(q):return len(set(i for (i,t),r in q.items()if r[k]<=d and r['status']=='lost'))
   print(d,counts(h),counts(s))
 # Direct segment minima from six-hourly across the actual coast near hourly closest approach
  lines=[]
  for (i,t),r in s.items():
   if (i,t+6)in s and r[k]<75:
    p0=xy(r);p1=xy(s[i,t+6]);lines.append(p0+(p1-p0)*(np.arange(361)/360)[:,None])
  print('one-minute linear six-hour curve minimum km',sh[k].km(np.vstack(lines)).min())
 # Check closeness over two bracketing days for full timestamp match
 near=[(i,t)for (i,t),r in h.items()if r[k]<50]
 for i,t in near:
  assert all((i,v)in a for v in range(t-t%6,t+(-t)%6+1))
print('six unavailable hourly',len(set(s)-set(a)),set(i for i,t in set(s)-set(a)))
print('boundary departures',len(set(s)&set(a)-set(h)))
assert {(i,t)for i,t in h if interp(b,(i,t))is None}=={(101702,stamp('2014-05-18T11:00Z'))}
