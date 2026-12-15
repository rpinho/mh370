from ranking import *
import statistics as st
def controls():
 rng=np.random.default_rng(1988)
 assert np.allclose(rank([1,3,1,np.nan]),[2.5,1,2.5,np.nan],equal_nan=True)
 assert np.allclose(rank([2,1,0]),[1,2,3])
 assert np.isnan(strat(np.full((48,120),np.nan)))
 x=np.arange(16).reshape(4,1,4,1)*np.ones((4,12,4,30))
 z=x.reshape(48,120)
 altered=x.copy();altered[0,:10,0,:]=np.nan
 assert abs(strat(altered.reshape(z.shape))-avg(z))<1e-12
 altered[0,10,0,:]=np.nan
 assert np.isnan(strat(altered.reshape(z.shape)))
 hits=0;error=[];scrambled=[]
 for i in range(4096):
  s=rng.normal(size=22)
  rng.shuffle(s)
  scrambled.append(rank(s)[target])
  s[target]=s.max()+1
  hits+=rank(s)[target]==1
  m1=rng.uniform(size=z.shape)<.7
  m2=rng.uniform(size=z.shape)<.4
  v,a,b=paired(np.where(m1,z+.0123,np.nan),np.where(m2,z,np.nan))
  error.append(abs((a-b)-.0123))
 print('max effect error',max(error),'highest recovery',hits,'mean scrambled rank',np.mean(scrambled),'scrambled wins',scrambled.count(1))
 assert hits==4096 and max(error)<1e-10 and abs(np.mean(scrambled)-11.5)<.4
def checks():
 annual=list(csv.DictReader(open('annual.csv')))
 assert len(annual)==264
 for b in ['Kd_490','adg_443']:
  m={y:[] for y in range(2003,2025)}
  for d in (65,73,81,89,97,'five'):
   sel=[q for q in annual if q['band']==b and q['window']==str(d)]
   assert len(sel)==22
   for q in sel:
    i=int(q['year']);x=float(q['raw'])
    if d=='five':assert np.isclose(st.mean(m[i]),x,atol=1.1e-10,equal_nan=True)
    else:m[i].append(x)
    if not np.isfinite(x): assert i==2022 and d in (89,97,'five');continue
    assert int(q['raw_rank'].split('.')[0])==sorted([float(z['raw']) for z in sel if z['raw']!='nan'],reverse=True).index(x)+1
  print(b,'all raw ranks verified by independent sorting')
def samples():
 data=list(csv.DictReader(open('composites.csv')))
 assert len(data)==220
 for q in data:
  y=int(q['year']);d=int(q['doy'])
  assert int(q['valid'])+int(q['missing'])==5760
  assert int(q['fill'])+int(q['outside_mask'])==int(q['missing'])
  expected={65:'0306',73:'0314',81:'0322',89:'0330',97:'0407'} if y%4 else {65:'0305',73:'0313',81:'0321',89:'0329',97:'0406'}
  assert q['nominal'][4:8]==expected[d]
 print('fractional support extremes',min(float(z['fraction']) for z in data),max(float(z['fraction']) for z in data))
 print('outside range',sum(int(z['outside_mask']) for z in data),'nonpositive',sum(int(z['nonpositive']) for z in data))
controls();samples();checks()
