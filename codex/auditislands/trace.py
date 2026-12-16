from summarize import *
def trace(root):
 rng=np.random.default_rng(37017);last=None;rows=[]
 for r in read('shifted'):
  shifts=rng.integers(360,16800-360,size=4)
  if r['passed']=='0':continue
  if last!=key(r):
   date='2014-03-'+r['day'].zfill(2);tracks=read_day(root,date,[])
   start=ob.UTCDateTime(date)+int(r['hour'])*3600+60
   d={s.code:raw(tr,start,8400,s.scale)for s,tr in zip(syn.STATIONS,tracks)}
   e=features(d);bank=precompute_station_ncc_bank(e[0]);last=key(r)
  i=np.flatnonzero((G[0]==float(r['lat']))&(G[1]==float(r['lon'])))[0]
  values=[];npass=0
  for k,s in enumerate(syn.STATIONS):
   w=np.argmin(abs(np.array(TEMPLATE_CODA_WIDTHS_S)-(8.+.004*TT[1][i,k])))
   u=float(r['t'])+TT[0][i,k]
   c=(round(u*2)-shifts[k])%16800;l=(c+np.arange(-6,7))%16800
   n=bank[k,w,l].max();z=e[0][k,l].max();sp=e[1][k,l].max()
   values.append(max(0.,n)*(1+.15*max(0.,sp))*np.log1p(max(0.,z)))
   hit=int(n>=.35 and z>=2);npass+=hit
   rows.append(dict(day=r['day'],hour=r['hour'],rep=r['rep'],station=s.code,seconds=c/2,utc=str(start+c/2),ncc=n,z=z,hit=hit,value=values[-1]))
  values.sort()
  assert np.isclose(float(r['score']),np.minimum(values[-3:],1.5*values[-2]).mean(),atol=1e-5) and npass==int(r['hits'])
 wr('origins',rows)
 for group in [True,False]:
  v=[a for a in rows if a['hit'] and ((a['day']=='12' and a['hour']=='6')==group)]
  for s in STATIONS[:4]:
   y=[i for i in v if i['station']==s.code]
   print(group,s.code,len(y),sorted(x['seconds'] for x in y)if group else '',max([x['z']for x in y]or[0]))
if __name__=='__main__':trace(Path(sys.argv[1]))
