from compare import *
def vect(a,b):
 az,_,d=G.inv(a[:,0],a[:,1],b[:,0],b[:,1])
 return np.c_[np.sin(np.deg2rad(az)),np.cos(np.deg2rad(az))]*d[:,None]
def independent(f,q):
 loc=[np.searchsorted(a,j)-1 for a,j in zip(f.grid,q.T)]
 w=[(v-a[k])/(a[k+1]-a[k])for a,v,k in zip(f.grid,q.T,loc)]
 out=0
 for z in np.ndindex(2,2,2):
  out=out+np.prod([u if flag else 1-u for flag,u in zip(z,w)],axis=0)[:,None]*f.values[tuple(i+j for i,j in zip(loc,z))]
 return out
def run():
 rng=np.random.default_rng(861)
 r=list(csv.DictReader(open('episodes.csv')))
 def col(k):return np.array([float(j[k]) for j in r])
 d=col('dt_s');time=np.array([(dt.datetime.fromisoformat(j['start'])-origin).total_seconds()/86400 for j in r])
 a=np.c_[col('x0'),col('y0')];b=np.c_[col('x1'),col('y1')]
 obs=vect(a,b)/d[:,None]
 q=np.c_[time+d/172800,a[:,::-1]]
 p=q.copy();p[:,1:]=b[:,::-1]
 daily=bran()
 if '--bran'not in sys.argv:daily.update(hycom())
 shift=(origin.date()-start).days
 z=np.load('../../flapnative/src/ocean.npz')
 W=RGI((z['wndt']+.25-shift,z['wndy'],z['wndx']),np.stack([z['uwnd'],z['vwnd']],axis=-1)*.1)
 H=RGI((np.arange(510)-shift,np.arange(105)/2-48,np.arange(185)/2+30),np.load('../../flapwave/src/wave.npz')['uv'])
 values={}
 for name,f in list(daily.items())+[('wind',W),('stokes',H)]:
  test=rng.uniform([9,-21.9,54.8],[55,-21.2,56.6],(4096,3))
  check=independent(f,test);assert np.allclose(f(test),check,equal_nan=True)
  assert np.sum(norm(f(test)-check[rng.permutation(len(test))])<1e-4)<32
  pred=f(q);values[name]=pred
  finite=np.isfinite(pred).all(1)
  print(name,finite.sum(),np.round(pred.T,3))
  for off in [-60,60]:
   assert np.nanmax(abs(f(q+[off/86400,0,0])-pred))<.01
  if name in daily:
   mid=(p+q)/2
   assert np.nanmax(abs(f(mid)-pred))<.03
 cases={'none':obs*0,'stokes':values['stokes'],'wind_0.5pct':.005*values['wind'],'wind_1.2pct':.012*values['wind']}
 tides=list(csv.DictReader(open('tidal.csv')))
 assert len(tides)==5 and all((a['start'],a['end'],a['cycle'])==(b['start_utc'],b['end_utc'],b['cycle'])for a,b in zip(r,tides))
 for source in ('','nearest_','utide_','reversed_phase_'):
  tidal=np.array([[float(row[source+k+'_ms']) for k in ('east','north')] for row in tides])
  cases[source+'tide']=tidal;cases[source+'tide_plus_stokes']=tidal+values['stokes']
 table=[]
 for name in daily:
  pred=values[name]
  for case,term in cases.items():
   model=pred+term;good=np.isfinite(model).all(1)
   groups=[('all',good),('common',good&np.logical_and.reduce([np.isfinite(values[j]).all(1)for j in daily]))]
   for label,g in groups:
    if not g.any():continue
    v=model[g];a0=obs[g]
    e=norm(a0-v);err=e-norm(a0)
    loo=(err.sum()-err)/(len(v)-1) if len(v)>1 else np.array([np.nan])
    table.append([name,case,label,len(v),e.mean(),norm(a0).mean(),sum(err<0),sum(v[:,0]*a0[:,0]>0),sum(v[:,1]*a0[:,1]>0),min(loo),max(loo)])
 with open('stress.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow('model term group n mae zero wins east_agree north_agree loo_min loo_max'.split());w.writerows(table)
if __name__=='__main__':run()
