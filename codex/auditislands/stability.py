from transfer import *
def comparisons(root):
 rows=[]
 def compare(day,hr,d):
  t=np.arange(0.,2101,2)
  def crop(duration):return {key:dict(a,vel=a['vel'][:round(a['fs']*duration)]) for key,a in d.items()}
  lengths=[5400,8400] if day!=8 else [5100,5200,5300,5400]
  for l in lengths:
   e=features(crop(l));z=score(e,t)
   idx=np.flatnonzero((G[0]==saved['best_lat'])&(G[2]==saved['best_theta']))[0]
   rows.append(dict(day=day,hour=hr,length=l,**result(z),published_node=z['score_grid'][idx,int(saved['best_t0_s']/2)]))
 d={s.code:raw(ob.read('records/'+s.code+'.mseed')[0],ob.UTCDateTime('2014-03-08'),5400,s.scale)for s in STATIONS[:4]}
 compare(8,0,d)
 for day in range(1,16):
  date=f'2014-03-{day:02d}'
  if date in CONTROL_DATES or date==TARGET_DATE:continue
  if any((root/"raw"/s.code/(date+".mseed")).stat().st_size==0 for s in STATIONS[:4]):continue
  tracks=read_day(root,date,[])
  for hr in range(0,24,3):
   start=ob.UTCDateTime(date)+hr*3600+60
   d={s.code:raw(tr,start,8400,s.scale)for s,tr in zip(syn.STATIONS,tracks)}
   if any(r is None or np.ma.is_masked(r['vel'])for r in d.values()):continue
   compare(day,hr,d)
 wr('stability',rows)
if __name__=='__main__':comparisons(Path(sys.argv[1]))
