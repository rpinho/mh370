from source2 import *
from compare import *
def field(n,k):
 m=json.load(open('raw/'+n+'.json'))['metadata']
 return np.frombuffer(blosc.decompress(Path(f'raw/{n}-{k}-0').read_bytes()),dtype=m[k+'/.zarray']['dtype'])
def fetchall():
 rawh=limit(load('hourly'));raw6=load('6hour');six=limit(raw6)
 h,uh=source('zarr');f,uf=source('z6');h2,u2=source('zalt')
 assert np.all(field('zarr','location_type')==1)
 loc=dict(zip(field('zalt','id'),field('zalt','location_type')))
 assert set(loc.values())=={0,1}
 assert set(h)==set(f)==set(h2)
 assert {id for id,t in rawh}=={i for i in h if ('drifter_hourly_'+str(i)+'.nc,') in Path('raw/dascsv').read_text()}
 ids={int(i)for i in field('zarr','ID')}
 assert len(ids)==19396
 # All real IDs preserve full precision.
 H={};F={};checks={}
 for id in h:
  assert (h[id]['ids']==id).all()
  for a in h2[id]:
   if not np.array_equal(h[id][a],h2[id][a],equal_nan=True):
    raise ValueError(('Version drift',id,a))
  for source_dict,out in [(h2[id],H),(f[id],F)]:
   t=source_dict['time']/3600
   assert np.all(t==t.astype(int)) and np.all(np.diff(t)>0)
   good=(t>=start-6)&(t<=end+6)
   for j in np.flatnonzero(good):
    row={a:source_dict[a][j].item() for a in source_dict}
    row['location']='GPS' if loc[id]else 'Argos'
    row['status']='attached' if row['drogue_status'] else 'lost'
    row['x']=row['lon'];row['y']=row['lat']
    assert (id,int(t[j])) not in out
    out[id,int(t[j])]=row
 H0={k:r for k,r in H.items()if valid(k[1],(r['x'],r['y']))}
 F0={k:r for k,r in F.items()if valid(k[1],(r['x'],r['y']))}
 print('v2.01.1',len(H0),'Sep23',len(F0))
 assert set(six)==set(F0) and set(rawh)<=set(H0)
 for a,b in [(six,F0),(rawh,H0)]:
  deviation=1000*dist(np.array([pos(a[k])for k in a]),np.array([[b[k]['x'],b[k]['y']]for k in a]))
  print('maximum coordinate discrepancy m',max(deviation));assert max(deviation)<.3
  assert all(status(a[k])==b[k]['status']for k in a)
 for k in rawh:assert H0[k]['location']==rawh[k]['location_type']
 meta={id:r for (id,t),r in six.items()}
 assert all((r['status']=='lost')==(t>stamp(meta[id]['drogue_lost_date'])>0)for (id,t),r in H0.items())
 print(Counter((a['status'],a['location'])for a in H0.values()))
 print('flags',(np.unique(field('zalt','location_type'),return_counts=True)))
 return H0,F0,H,F,{**uh,**uf,**u2}
if __name__=='__main__':fetchall()
