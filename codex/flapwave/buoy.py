from run import *
from datetime import date
from pyproj import Geod
def runcheck():
 a,b=load(origin('indian_holdout/ocean.npz'))
 w,_=stokes()
 base=(a,b)
 zero=Grid(np.linspace(a.x0,a.x0+a.dx*(a.nx-1),a.nx),np.linspace(a.y0,a.y0+a.dy*(a.ny-1),a.ny),a.tx,np.zeros_like(a.values))
 target=origin('indian_holdout/validation.csv')
 for d in (30,90):
  sub=[r for r in csv.DictReader(target.open())if r['day']=='2015-01-01'and int(r['duration'])==d]
  group=[r for r in sub if r['wind']=='0']
  assert len(set(r['id']for r in group))==len(group)==26
  obs=np.array([[float(r[k])for k in ('obs_x','obs_y')]for r in group])
  xy=np.array([[float(r[k])for k in ('x','y')]for r in group])
  day=(date(2015,1,1)-date(2014,3,8)).days
  res={}
  for label,kwargs in [('current',{}),('shortcut',dict(frac=.012)),('current_wave',dict(wave=w,weight=1)),('wave',dict(wave=w,weight=1))]:
   p=integrate((zero,b) if label=='wave' else base,xy,d,start=day,**kwargs)
   if label in ('current','shortcut'):
    ctl=[r for r in sub if float(r['wind'])==kwargs.get('frac',0)]
    assert [r['id']for r in ctl]==[r['id'] for r in group]
    assert np.allclose(p[:,:2],np.array([[float(r[k])for k in ('model_x','model_y')]for r in ctl]),rtol=0,atol=1e-9)
   e=Geod(ellps='WGS84').inv(*p[:,:2].T,*obs.T)[2]/1000
   e[p[:,3]!=0]=np.nan;res[label]=e
  ok=np.all(np.isfinite(list(res.values())),axis=0)
  for label,e in res.items():print(d,label,sum(ok),round(np.median(e[ok]),2),sum(e[ok]<120),'closer than shortcut',sum(e[ok]<res['shortcut'][ok]))
if __name__=='__main__':runcheck()
