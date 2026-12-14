from compare import *
def passws():
 a=[]
 for day in list(range(1,11))+list(range(14,32)):
  z=np.frombuffer(gzip.decompress((sat/f'W201405{day:02d}.gz').read_bytes()),'u1').reshape(2,9,720,1440)[:,:,152:240,40:500]
  t,s,d,r=z[:,0],z[:,7],z[:,8],z[:,6]
  p,j,k=np.where((s<=250)&(t<=240)&(d<=240)&(r==0))
  ix=p,j,k
  a.append((np.full(len(j),day-1),p,j,k,24*(day-1)+t[ix]*.1,s[ix]*.2*np.exp(1j*np.deg2rad(90-d[ix]*1.5))))
 return tuple(np.concatenate(g)for g in zip(*a))
def at(grid,t,y,x):
 return np.concatenate([evalgrid(grid,t[i:i+100000],y[i:i+100000],x[i:i+100000]) for i in range(0,len(t),100000)])
def run():
 grids=modelgrid()
 date,o,j,k,t,z,strict=satellite()
 cases=[('ASCAT',date,o,j,k,t,z,strict),('WindSat',*passws(),True)]
 summary=[];lagdata=[]
 for name,dates,orbit,iy,ix,utc,obs,mask in cases:
  # Strict geography. Evaluate labels at valid UTC minus forecast period.
  inside=mask&(lon[ix]>=28.125)&(lon[ix]<=123.75)&(lat[iy]>=-50.4752)
  t,y,x,z,day,oo,gy,gx=[q[inside]for q in (utc,lat[iy],lon[ix],obs,dates,orbit,iy,ix)]
  # Independently test held-out dates and disjoint sectors.
  subgroups={'all':np.ones(len(x),bool),'first15':day<15,'last16':day>=15,'west':x<75,'east':x>=75,'morning':oo%2==0,'evening':oo%2==1}
  if name=='ASCAT':subgroups.update(A=oo<2,B=oo>=2)
  for h,g in zip((6,12),grids[:2]):
   base=at(g,t,y,x);physical=at(g,t-6,y,x)
   def stats(label,vec,obs):
    valid=np.isfinite(vec)&np.isfinite(obs)
    diff=(vec-obs)[valid];dist=abs(diff)
    summary.append([name,h,label,valid.sum(),*[f'{v:.5f}'for v in (diff.real.mean(),diff.imag.mean(),np.median(dist),np.percentile(dist,90),np.sqrt(np.mean(dist**2)))]])
   stats('nominal',base,z);stats('actual UTC reference+6',physical,z)
   daily=[]
   for d in np.unique(day):
    sel=day==d
    daily.append(np.mean(abs(base[sel]-z[sel])**2)-np.mean(abs(physical[sel]-z[sel])**2))
   summary.append([name,h,'days lower squared error after valid time correction',sum(np.array(daily)>0),'','','','',f'of {len(daily)}'])
   if name=='ASCAT':
    zd,ma,mb=monthly(gy,gx,day,oo,np.ones(len(z),bool),[z,base,physical])
    stats('month pass raw',ma,zd)
    stats('month pass corrected',mb,zd)
    ts,ys,xs,vals=g
    # Valid-time snapshots lying in UTC calendar May.
    for lead in (0,6):
     selected=(ts+lead>=0)&(ts+lead<744)
     med=RGI((ys,xs),vals[selected].mean(axis=0))((Y,X))
     stats(f'month unweighted raw labels plus {lead}h',med,zd)
  for lag in range(-10,1):
   pred=at(grids[0],t+lag,y,x)
   mse=abs(pred-z)**2
   for key,sel in subgroups.items():
    lagdata.append([name,key,lag,sel.sum(),f'{np.mean(mse[sel])**.5:.5f}'])
  print(name,'done',flush=True)
 for file,header,rows in [('valid.csv',['platform','interval','test','n','mean_u','mean_v','median','p90','rms_or_days'],summary),('offset.csv',['platform','subset','label_time_minus_satellite_time_h','n','rms'],lagdata)]:
  with open(file,'w')as f:
   c=csv.writer(f,lineterminator='\n');c.writerow(header);c.writerows(rows)
if __name__=='__main__':run()
