from rawmeta import *
sites=['Reunion100','Reunion50','Mauritius50','Madagascar50','Mozambique50']
def shore(site):return site.replace('100','').replace('50','')
def radius(site):return 100 if site=='Reunion100' else 50
def timestamp(h):return dt.datetime.fromtimestamp(int(h)*3600,dt.UTC).strftime('%Y-%m-%dT%H')if h>=0 else ''
def distances(x,source):
 lines=resolve(source)
 D={n:distance(x,v)for n,v in lines.items()}
 center=np.array([55.53,-21.12])
 D['center']=d_geo(x,np.tile(center,(len(x),1)))
 return D
def state(hours,dist,code,end,ds,cap,R=50,local=25,horizon=30,persist=0):
 # hours and distances begin at first observed entry. cap is final near-shore GDP-end distance, ds is last available fix distance.
 onset=hours[0];limit=onset+24*horizon
 for j in range(1,len(hours)):
  if hours[j-1]>=limit:return 'retained',j-1
  if hours[j]-hours[j-1]>24:return 'censored_gap',j-1
  if hours[j]>limit:return 'retained',j-1
  if dist[j]>2*R:
   k=np.searchsorted(hours,hours[j]+persist)
   if k<len(hours) and hours[k]<=limit and np.all(dist[j:k+1]>2*R) and not np.any(np.diff(hours[j:k+1])>24):return 'escape',j
 if len(hours) and hours[-1]>limit:return 'retained',len(hours)-1
 if 0<code and end>=0 and -18<=end-hours[-1]<=24 and end<=limit:
  if code==1 and cap<=local:return 'ground',len(hours)-1
  if code==1:return 'censored_offshore',len(hours)-1
  if len(hours) and hours[-1]>=limit:return 'retained',len(hours)-1
  return 'censored_other',len(hours)-1
 if hours[-1]>=limit:return 'retained',len(hours)-1
 return 'censored_end',len(hours)-1
def drogue(h,loss,end):
 if loss==0:return 'uncertain'
 if loss<0 or loss==end or h<loss:return 'attached'
 if h<loss+24:return 'loss_day'
 return 'lost'
def tests():
 rng=np.random.default_rng(949);tot=0
 for i in range(3000):
  n=int(rng.integers(2,119));h=170000+np.arange(n)*6;d=rng.uniform(0,99,n);d[0]=39
  assert state(h,d,1,h[-1],0,2)[0]=='ground'
  assert state(h,d,3,h[-1],0,2)[0]=='censored_other'
  assert state(h,d,1,h[-1],0,31)[0]=='censored_offshore'
  j=rng.integers(1,n);d[j]=101
  assert state(h,d,1,h[-1],0,2)==('escape',j)
  h[j:]+=72
  assert state(h,d,1,h[-1],0,2)[0]=='censored_gap'
  tot+=1
 assert drogue(128,0,136)=='uncertain' and drogue(137,136,136)=='attached' and drogue(160,136,200)=='lost'
 h=np.r_[np.arange(121)*6,780]
 assert state(h,np.zeros(122),1,780,0,1)==('retained',120)
 assert state(h[:-1],np.zeros(121),1,720,0,1)==('ground',120)
 assert state(h[:-1],np.zeros(121),1,744,0,1)==('retained',120)
 assert state(np.arange(122)*6,np.zeros(122),1,720,0,1)[0]=='retained'
 print('synthetic sets',tot)
def eventrows(meta,pos,D):
 out=[]
 for i,e in enumerate(meta):
  b,eidx=e['begin'],e['stop'];X=pos[b:eidx];h=X[:,0];code=e['death'];end=e['end'];loss=e['loss']
  for site in sites:
   R=radius(site);s=shore(site)
   d=D['center'if R==100 else s][b:eidx]
   hits=np.flatnonzero(d<=R)
   if not len(hits):continue
   j=hits[0];entry=h[j];v=h[j:];dr=d[j:];cap=D[s][len(pos)+i]
   ds=D[s][eidx-1]
   def result(**options):return state(v,dr,code,end,ds,cap,R,**options)
   label,q=result()
   tail_state=('unknown'if not np.isfinite(e['end_lon'])else 'far')if np.isinf(cap)else round(cap,3)
   gapkm=d_geo(np.array([[e['end_lon'],e['end_lat']]]),X[-1:,1:])[0]
   strict=label if label!='ground'or(ds<=25 and gapkm<=25)else 'censored_geometry'
   eventual=code==1 and cap<=25 and -18<=end-v[-1]<=24
   second=''
   if label=='escape':
    extra=np.flatnonzero((v>v[q])&(dr<=R))
    if len(extra):
     t=extra[0]
     second=state(v[t:],dr[t:],code,end,ds,cap,R)[0]
   age=(entry-e['start'])/24
   observed=j>0 and h[j]-h[j-1]<=24
   known=status=drogue(entry,loss,end)
   if known=='attached' and loss!=end and loss>entry and loss<=v[q]:status='changed'
   localend=0<=max(v[-1],end)-entry<=720 and code==1 and cap<=25 and -18<=end-v[-1]<=24
   repeated=label=='escape' and np.any((v>v[q])&(v<=entry+720)&(dr<=R))
   row=dict(site=site,id=e['id'],kind=e['buoy'],time=timestamp(entry),entry_lon=X[j,1],entry_lat=X[j,2],entry_km=dr[0],age_days=age,observed_inbound=observed,drogue=known,through=status,drogue_date=timestamp(loss),end_date=timestamp(end),last_fix=timestamp(h[-1]),same_loss_end=bool(loss==end and end>0),code=code,end_lon=e['end_lon'],end_lat=e['end_lat'],end_to_coast_km=tail_state,last_to_coast_km=ds,result=label,when=timestamp(v[q]),days=(v[q]-entry)/24,event_lon=X[j+q,1],event_lat=X[j+q,2],exit_km=dr[q],strict=strict,last_end_km=gapkm,second=second,terminal_local=bool(eventual),terminal_local90=bool(eventual and max(end,v[-1])-entry<=2160),ground10=result(local=10)[0],persistent=result(persist=48)[0],any_ground=result(local=np.inf)[0],day7=result(horizon=7)[0],day60=result(horizon=60)[0],day90=result(horizon=90)[0],returned=bool(repeated),grounded_in30=bool(localend),near5=bool(np.any(D[s][b+j:b+j+q+1]<=5)),near10=bool(np.any(D[s][b+j:b+j+q+1]<=10)))
   out.append(row)
 return out
def wilson(k,n):
 if not n:return (np.nan,np.nan)
 z=1.95996398454;p=k/n;r=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))
 return ((p+z*z/2/n-r)/(1+z*z/n),(p+z*z/2/n+r)/(1+z*z/n))
def summary(rows,site,name='all',key='result',resample=False):
 N=len(rows)
 if not N:return None
 c=collections.Counter(row[key]for row in rows)
 a,b,r=c['ground'],c['escape'],c['retained'];u=N-a-b-r
 lo,hi=wilson(a,N);elo,ehi=wilson(b,N)
 Y={int(v['time'][:4])for v in rows}
 q1=q2=np.nan
 if resample:
  yl=sorted(Y);counts=np.array([[sum(1 for v in rows if int(v['time'][:4])==y and v[key]=='ground'),sum(1 for v in rows if int(v['time'][:4])==y)]for y in yl])
  R=np.random.default_rng(325).integers(len(yl),size=(5000,len(yl)))
  A=counts[R].sum(axis=1);q1,q2=np.quantile(A[:,0]/A[:,1],[.025,.975])
 return dict(site=site,group=name,key=key,n=N,years=len(Y),first=min(Y),last=max(Y),ground=a,escape=b,retained=r,censored=u,p_ground=a/N,wilson_min=lo,wilson_max=hi,annual_min=q1,annual_max=q2,p_escape=b/N,escape_lo=elo,escape_hi=ehi,known_rate=a/(N-u)if N>u else None,censor_upper=(a+u)/N)
def stats(rows):
 ans=[]
 for s in sites:
  sub=[r for r in rows if r['site']==s];assert len({r['id']for r in sub})==len(sub)
  ans.append(summary(sub,s,resample=True))
  for k in ['attached','lost','uncertain','loss_day']:
   ans.append(summary([r for r in sub if r['drogue']==k],s,k,resample=True))
  for name,p in [('age_gt7',lambda r:r['age_days']>7),('inbound',lambda r:r['observed_inbound']),('persistent_drogue',lambda r:r['through']=='attached'),('known_lost_inbound',lambda r:r['observed_inbound']and r['drogue']=='lost'),('exclude_same_end',lambda r:not r['same_loss_end']),('2010_2019',lambda r:2010<=int(r['time'][:4])<=2019),('SVP_only',lambda r:r['kind'].startswith('SVP')),('near5',lambda r:r['near5']),('near10',lambda r:r['near10'])]:
   ans.append(summary([r for r in sub if p(r)],s,name))
  ans.append(summary([r for r in sub if r['second']],s,'return_after_escape',key='second'))
  for key in ['day7','day60','day90','ground10','persistent','any_ground','strict']:
   ans.append(summary(sub,s,key=key))
 return [x for x in ans if x]
def run():
 tests();meta,pos=lines()
 ends=np.array([[e['end_lon'],e['end_lat']]for e in meta])
 pts=np.vstack([pos[:,1:],ends])
 for name,src in [('primary','gshhg_high.zip'),('alt','coast.zip')]:
  D=distances(pts,src);R=eventrows(meta,pos,D)
  save(name+'_events',R)
  B=stats(R);save(name+'_summary',B)
  for b in B:
   if b['group']=='all'and b['key']=='result':print(b)
if __name__=='__main__':run()
