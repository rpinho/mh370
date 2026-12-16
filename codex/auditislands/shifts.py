from summarize import *
def shifts(root):
 rng=np.random.default_rng(37017);tab=[];last='';t=np.arange(0.,5401.,2)
 for r in read('noise'):
  date='2014-03-'+r['day'].zfill(2)
  if date!=last:last=date;tracks=read_day(root,date,[])
  start=ob.UTCDateTime(date)+int(r['hour'])*3600+60
  d={s.code:raw(tr,start,8400,s.scale)for s,tr in zip(syn.STATIONS,tracks)}
  e=features(d);bank=precompute_station_ncc_bank(e[0])
  def roll(x,s):return np.stack([np.roll(y,i,axis=-1)for y,i in zip(x,s)])
  for j in range(32):
   s=rng.integers(360,16800-360,size=4)
   z=score_detector_c(roll(e[0],s),roll(e[1],s),np.ones(4,bool),*TT,t,*G,ncc_bank=roll(bank,s))
   tab.append(dict(day=r['day'],hour=r['hour'],rep=j,**result(z)))
  if len(tab)%320==0:print(len(tab),flush=True)
 wr('shifted',tab);print(len(tab),sum(i['passed']for i in tab))
if __name__=='__main__':shifts(Path(sys.argv[1]))
