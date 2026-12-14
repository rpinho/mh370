from audit import *
def xy(r):return np.array([r['x'],r['y']])
def interp(d,k):
 i,t=k
 low=(i,t-t%6);hi=(i,t+(-t)%6)
 if low not in d or hi not in d:return None
 a=xy(d[low]);b=xy(d[hi])
 return a+(b-a)*(t%6)/6.
def printrow(tag,x,roundto=3):
 if len(x):print(tag,len(x),np.round(np.percentile(x,[50,95,100]),roundto))
def seis(d,h):
 # WGS84 initial displacement vectors difference in local east-north frames
 results=[]
 for (i,t),r in h.items():
  if t%6 or (i,t)not in d or (i,t+6)not in d or (i,t+6)not in h:continue
  if any((i,t+j)not in h for j in range(7)):continue
  def vec(a):
   az,_,m=geo.inv(*xy(a[i,t]),*xy(a[i,t+6]))
   return m*np.array([np.sin(np.deg2rad(az)),np.cos(np.deg2rad(az))])/1000.
  A=vec(h);B=vec(d)
  results.append((i,t,r['status'],r['location'],r['R'],r['M'],np.linalg.norm(A),np.linalg.norm(B),np.linalg.norm(A-B)))
 return results
def coast(d,sh):
 a=np.array([xy(r)for r in d.values()])
 for k,s in sh.items():
  dd=s.km(a)
  for r,m in zip(d.values(),dd):r[k]=m
def main():
 h,s,hall,sall,u=fetchall();sh=shores()
 for d in h,s:coast(d,sh)
 keys=[k for k in sorted(h)if interp(sall,k)is not None]
 assert all(h[k]['status']==sall[k]['status']for k in keys if k in sall)
 ids=np.array([i for i,t in keys])
 t=np.array([t for i,t in keys])
 exact=t%6==0;lost=np.array([h[k]['status']=='lost'for k in keys]);gps=np.array([h[k]['location']=='GPS'for k in keys])
 p=np.array([xy(h[k])for k in keys]);q=np.array([interp(sall,k)for k in keys])
 diff=dist(p,q)
 print('Unmatched',set(h)-set(keys))
 # Independent interpolation via local 6h bracketing and shortest geodesic
 a=np.array([xy(sall[i,v-v%6])for i,v in keys]);b=np.array([xy(sall[i,v+(-v)%6])for i,v in keys])
 az,_,meters=geo.inv(*a.T,*b.T)
 q2=np.array(geo.fwd(*a.T,az,meters*(t%6)/6)[:2]).T
 printrow('geodesic alternative deviation m',dist(q,q2)*1000)
 # Separate inter-product spread from within-hourly sensitivity to sampling every sixth hour
 same=np.array([interp(hall,k)is not None and all((k[0],v)in hall for v in range(k[1]-k[1]%6,k[1]+(-k[1])%6+1))for k in keys])
 x=np.array([interp(hall,k) for k,g in zip(keys,same)if g])
 within=np.full(len(t),np.nan);within[same]=dist(p[same],x)
 # Per sample and split summaries
 RR=sh['R'].km(p);MM=sh['M'].km(p)
 dq={k:s0.km(q)for k,s0 in sh.items()}
 for k,s0 in sh.items():
  aa=s0.verify(p)
  printrow(k+' geodesic dense discrepancy, m',aa*1000)
  printrow(k+' dense discrepancy within 50km, m',aa[s0.km(p)<50]*1000)
  assert aa.max()<.002 and max(aa[s0.km(p)<50])<.0002
 for label,g in [('All',t>0),('Lost',lost),('attached',~lost),('lost GPS',gps&lost),('lost Argos',~gps&lost),('R50',RR<=50),('R25',RR<=25),('M50',MM<=50),('R50 lost',lost&(RR<=50)),('R10 lost',lost&(RR<=10)),('M50 lost',lost&(MM<=50))]:
  print(label,len(set(ids[g])))
  for tag,cut in [('exact',exact),('intervening',~exact)]:
   printrow(tag,diff[g&cut])
  printrow('same-product downsampling',within[g&~exact&same])
 with open('match.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['id','utc','status','location','hourly_lon','hourly_lat','hourly_reported_gap','six_or_interp_lon','six_or_interp_lat','exact_utc','separation_km','hourly_subsample_offset_km','hourly_R_km','six_or_interp_R_km','hourly_M_km','six_or_interp_M_km'])
  for j,k in enumerate(keys):w.writerow([k[0],stampstr(k[1]),h[k]['status'],h[k]['location'],*np.round(p[j],7),round(h[k]['gap'],3),*np.round(q[j],7),int(exact[j]),*np.round([diff[j],within[j],RR[j],dq['R'][j],MM[j],dq['M'][j]],5)])
 with open('closest.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['shore','id','status','location','n_hourly','n_six','hourly_utc','km_hourly','hourly_on_6h_grid_utc','km_hourly_on_6h_grid','six_utc','km_six','lin_six_utc','km_lin_six','km_same_time_sep_at_hourly_min','km_center_min_hourly','km_center_min_six'])
  for name in sh:
   for id in sorted(set(ids)):
    g=ids==id
    rr=RR if name=='R'else MM
    def which(z,g):return np.argmin(np.where(g,z,np.inf))if g.any()else None
    ii=which(rr,g);jj=which(rr,g&exact);ll=which(dq[name],g)
    b=[k for k in s if k[0]==id];kk=min(b,key=lambda k:s[k][name])
    center=centers[name]
    w.writerow([name,id,h[keys[ii]]['status'],h[keys[ii]]['location'],sum(k[0]==id for k in h),len(b),stampstr(t[ii]),round(rr[ii],5),stampstr(t[jj])if jj is not None else '',round(rr[jj],5)if jj is not None else '',stampstr(kk[1]),round(s[kk][name],5),stampstr(t[ll]),round(dq[name][ll],5),round(diff[ii],5),round(dist(p[g],center).min(),5),round(dist(np.array([xy(s[k])for k in b]),center).min(),5)])
 disp=seis(s,h)
 with open('displace.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['id','utc','status','location','R_km','M_km','hourly_displacement_km','six_displacement_km','vector_difference_km'])
  for i,v,st,loc,*r in disp:w.writerow([i,stampstr(v),st,loc,*np.round(r,5)])
 for kind in ['all','lost','R50','M50']:
  a=np.array([x[6:]for x in disp if kind=='all'or x[2]=='lost' and (kind=='lost' or (x[4]if kind=='R50'else x[5])<=50)])
  printrow(kind+' six-hour displacement discrepancy km',a[:,2])
  printrow(kind+' six-hour hourly displacement km',a[:,0])
if __name__=='__main__':main()
