from flow import *
from getlocal import first
from score import distance,win
def coords(r):return (float(r['longitude']),float(r['latitude']))
fmt='%Y-%m-%dT%H:%M:%SZ'
def run():
 starts=first();a=read('local.csv')[1:];b=read('localplus.csv')[1:]
 seen={(q['ID'],q['time']):q for q in b}
 assert len(a)==len({(q['ID'],q['time'])for q in a})
 assert len(b)==len(seen) and set(starts)=={q['ID'] for q in b}
 for q in a:
  if q['ID']in starts:assert q==seen[q['ID'],q['time']]
 keys={(r['ID'],r['time'])for r in a};assert all((r['ID'],r['time'])in keys for r in b if r['time']<='2015-06-29T18:00:00Z'and 80<=float(r['longitude'])<=105 and -42<=float(r['latitude'])<=-28)
 sets={n:{r.get('id',r.get('ID'))for r in read(n+'.csv')}for n in ['prior','extra','starts','wide']}
 tests=[z for z in axes()if z['label']in ['A_SE','C5_C7']]
 sites=[(92.69278,-34.81045),(92.435,-35.87)]+[(float(q['x']),float(q['y']))for q in read('outline.csv')if q['n']in ('C5','C7')]
 grids=load()
 out=[]
 from drift import integrate as other,stokes,load as cload
 old=cload('ocean.npz');wave,_=stokes()
 err=0
 for ID,z in starts.items():
  day=dt.datetime.strptime(z['time'],fmt);start=(day-dt.datetime(2014,3,8)).total_seconds()/86400
  p=[coords(z)]
  for a0 in tests:
   for sign in [1,-1]:p.append(G.fwd(*p[0],a0['az'],a0['km']*1000*sign)[:2])
  labels=np.repeat(np.arange(3),5)
  traj=integrate(grids,start,labels,np.tile(p,(3,1)),days=(7,30))
  nearest=min(distance(p[0],s)for s in sites)
  for d,(xy,res)in traj.items():
   q=seen.get((ID,(day+dt.timedelta(days=d)).strftime(fmt)))
   for k in range(3):
    m=labels==k;pts=xy[m]
    check=other(old,p,d,start=start,wave=wave,weight=int(k==2),frac=.012*int(k==1))
    assert np.array_equal(res[m],check[:,3])
    err=max(err,G.inv(*pts.T,*check[:,:2].T)[2].max())
    row=dict(ID=ID,day=z['time'],days=d,model=k,start_lon=p[0][0],start_lat=p[0][1],min_start_km=nearest,overlap='+'.join(v for v,n in sets.items()if ID in n),known=int(q is not None),error=distance(pts[0],coords(q))if q and not res[m][0] else np.nan)
    for j,axis in enumerate(tests):
     sl=slice(1+2*j,3+2*j)
     row[axis['label']]=np.mean([win(row['error'],distance(s,coords(q)))for s in pts[sl]])if q and not np.any(res[m][sl]) and not res[m][0] else np.nan
    out.append(row)
 assert err<.1
 print('Local full GDP/region cross-check',len(a),len(b),len(starts),'new',sum(not row['overlap']for row in out)//6,'min start',min(row['min_start_km']for row in out),'C max m',err)
 save('southern.csv',out)
 rows=[]
 for d in [7,30]:
  v=[r for r in out if r['days']==d]
  for field in ['error','A_SE','C5_C7']:
   scores=np.array([r[field] for r in v]).reshape(-1,3);sel=np.isfinite(scores).all(1);scores=scores[sel]
   avg=(np.median if field=='error' else np.mean)(scores,axis=0)
   rows.append(dict(days=d,field=field,n=len(starts),known=sum(r['known']for r in v)//3,common=sum(sel),current=avg[0],wind=avg[1],wave=avg[2],beats_wind=sum((scores[:,2]-scores[:,1])*(-1 if field=='error'else 1)>0)))
 save('region.csv',rows)
if __name__=='__main__':run()
