from compare import *
rng=np.random.default_rng(17011)
def controls():
 ax=(np.array([0.,6.]),np.linspace(-50,-15,6),np.linspace(72,118,6))
 p=rng.uniform([75,-48],[115,-17],(4096,2))
 for speed in [0.,.27,-.62]:
  v=np.zeros((2,6,6,2));v[...,0]=speed
  z=run(ax,v,p,0,12,.5)[0]
  lat=np.radians(p[:,1])
  exact=p.copy();exact[:,0]+=np.rad2deg(21600*speed*np.sqrt(1-G.es*np.sin(lat)**2)/(G.a*np.cos(lat)))
  assert np.max(km(z,exact))<1e-7
  assert np.all(km(z,exact[np.roll(np.arange(len(z)),1)])>.1)
  assert not np.isfinite(run(ax,v,p[:,::-1],0,12,.5)).any()
 q=readobs()
 assert len(q)==14 and np.max(km(q[:,:-1],q[:,1:]))<60
 for r in data:
  grid,b=hy(r)
  assert np.array_equal(np.flatnonzero(np.diff(grid[0])>3),[19,65])
  assert float(np.fromstring(list(filter(None,Path('hycom_axes').read_text().splitlines()))[-1],sep=',')[519])==124320
  assert (dt.datetime(2014,3,8)-dt.datetime(2000,1,1)).total_seconds()/3600==124320
 buf=(raw/rows('tiles')[0]['file']).read_bytes()
 for bad in [buf[:7],buf[:-1],buf[:-8],buf+b'junk',buf.replace(b'water_u',b'water_v')]:
  try:decode(bad,60,121)
  except (AssertionError,ValueError):continue
  raise AssertionError('bad DAP accepted')
 print('12288 analytic paths, 12288 swapped controls and mismatches, 14 clocks, five corruptions passed')
def accounting():
 assert len(rows('tiles'))==28 and len(rows('bran6'))==len(rows('hycom6'))==840
 for r in rows('summary'):
  v=np.array([[float(s[k])for k in ['bran','hycom','stay']]for s in rows('paired') if s['group']==r['group']and s['h']==r['h']])
  assert int(float(r['bran_wins']))==np.sum(v[:,0]<v[:,1])
  assert abs(float(r['diff'])-np.median(v[:,1]-v[:,0]))<.000002
  if r['h']!='reset':assert int(float(r['extreme']))==int(scores(v[:,[1,0,2]])[-2])
 for name in ['bran','hycom']:
  a=[r for r in rows(name)if r['h']=='6']
  b=[r for r in rows(name+'6')if r['h']=='0']
  assert [(r['id'],r['miss'],r['stay']) for r in a]==[(r['id'],r['miss'],r['stay'])for r in b]
  for k in data:
   result=next(r for r in rows('paired')if r['h']=='360'and r['id']==k['id'])
   if k['group']=='new':
    z=next(r for r in rows('stress')if r['id']==k['id']and r['hours']=='360')
    assert abs(float(z[name])-float(result[name]))<.7
 print('independent reset and reversal checks passed')
if __name__=='__main__':controls();accounting()
