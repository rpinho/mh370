from panel import *
rng=np.random.default_rng(6233)
for rep in range(32):
 a=rng.normal(size=(128,21,3))
 a[:,:,1:]=.75*a[:,:,:1]+.25*a[:,:,1:]
 a[:,0]+=12
 def direct(v):return (v[:,0]-v[:,1:].mean(1))/v[:,1:].std(1,ddof=1)
 assert (direct(a)>3).all() and (np.argmax(a,axis=1)==0).all()
 s=a.sum(axis=1,keepdims=True)-a
 q=(a*a).sum(axis=1,keepdims=True)-a*a
 z=(a-s/20)/np.sqrt((q-s*s/20)/19)
 assert np.allclose(z[:,0],direct(a),rtol=0,atol=1e-9)
 assert (np.argmax(z,axis=1)==0).all()
 assert (np.argmax(np.roll(z,1,axis=1),axis=1)!=0).all()
print('4096 injections, displacements and cross-formula checks passed')
rows=list(csv.DictReader(open('panel.csv')))
target=[r for r in rows if r['year']=='2014'and r['day']=='81'and r['lastyear']=='2023'and r['gate']=='0'and r['weighted']=='0']
assert len(target)==1
for gate in ['0','0.25','0.5']:
 for end in ('2023','2024'):
  table=[r for r in rows if r['weighted']=='0'and r['gate']==gate and r['lastyear']==end]
  top=[(r['year'],r['day'])for r in table if int(r['all_top'])]
  print(gate,end,len(table),top)
  print('min z',sorted([(float(r['min_z']),r['year'],r['day']) for r in table],reverse=True)[:4])
for band in ('pic','chlor_a','poc','Kd_490'):
 x=[];g=[]
 for y in range(2003,2024):
  p=next(Path(r['file'])for r in csv.DictReader(open('sources.csv'))if r['file'].endswith(f'{y}081_{band}.dods'if band!='poc'else f'{y}081.dods'))
  b=p.read_bytes().split(b'Data:\n')[1]
  n=50 if band=='Kd_490' else 48
  a=np.frombuffer(b,'>f4'if band=='chlor_a'else '>i4',n*(n+72),8).reshape(n,-1)
  if n==50:a=a[1:-1,1:-1]
  valid=a[a!=-32767].astype(float)
  x.append(valid.mean())
  g.append(len(valid))
 x=np.array(x);ref=np.delete(x,11)
 print(band,'all nonfill',1+sum(ref>x[11]),'z',(x[11]-ref.mean())/ref.std(ddof=1),'valid range',min(g),max(g))
 if band!='pic':assert max(x)==x[11]
for key in (0,1):
 q=[r for r in csv.DictReader(open('table3.csv'))if r['weighted']==str(key)]
 assert [r['band']for r in q if r['rank']!=r['printed_rank']]==['pic']
assert sum(int(r['all_top'])for r in rows if r['weighted']=='0'and r['gate']=='0'and r['lastyear']=='2023')==5
