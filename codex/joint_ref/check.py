from radio import *
def k(r):return r['w']+'_'+r['kind']
def ident(r):return k(r),r['sec'],r['a'],r['b']
def guard(x,y):return ident(x)==ident(y) and abs(float(x['h'])-float(y['h1']))<.001 and abs(float(x['sink'])-float(y['sink1']))<.001
def control():
 rng=np.random.default_rng(184)
 for i in range(2048):
  x=dict(w='R2',kind='mach',sec=120,a=6,b=9,h=rng.uniform(9000,12000),sink=rng.uniform(70,90))
  y=dict(x,h1=x['h'],sink1=x['sink'])
  assert guard(x,y)
  assert not guard(x,dict(y,h1=y['h1']+rng.uniform(.005,4)))
  assert not guard(x,dict(y,w='R1'))
  q=rng.uniform(-5,5)
  f=rng.uniform(-6,6,34)-q;f[0]=-7-q;f[-1]=7-q
  assert abs(f.max()-f.min()-14)<1e-9
  assert f.max()-(f.min()-.01)>14
 print('2048 valid versus mismatched identity and terminal altitude, bias and corrupted range')
def main():
 control()
 cases=[r for r in rows('narrow')if r['narrow']=='1']
 seeds=rows('starts')
 assert len(seeds)==len(cases)==143
 for x,y in zip(seeds,cases):
  assert guard(x,y)
  assert max(abs(float(y[b]))for b in ('dst','alt','freq'))<=.5
  lon,lat,h,U,V,sink=[float(x[v])for v in ('x','y','h','ve','vn','sink')]
  t=19177.443;a=np.array(ecef.transform(lon,lat,h));p=np.array(ecef.transform(lon,lat,0.))
  lon=np.deg2rad(lon)
  ue=np.array([-np.sin(lon),np.cos(lon),0]);up=(a-p)/h
  vel=ue*U+np.cross(up,ue)*V
  def ph(dt):return (1646652500*(norm(ephem(t+dt)-a-dt*(vel-up*sink))-norm(ideal-p-dt*vel))+3615152500*norm(ephem(t+dt)-perth))/299792458.
  hz=112-(ph(.15)-ph(-.15))/.3
  delay=(norm(ephem(t)-a)+norm(ephem(t)-perth))*2e6/299792458.-495679
  assert abs(hz-float(y['f1']))<.001 and abs(delay-float(y['b1']))<.001
 early={(k(r),r['sm']):r for r in rows('radio')if r['mode']=='ray'}
 fuels={(r['case'],r['turn']):r for r in rows('cost')if r['before']=='120'and r['step']=='2'}
 stress={(r['case'],r['turn'],r['factor']):r for r in rows('stress')}
 assert early.keys()==fuels.keys()and len(fuels)==8
 rs=list(csv.DictReader(open('residuals.csv')))
 assert len(rs)==136
 for q in sorted(set(r['case']for r in rs)):
  rowsq=[r for r in rs if r['case']==q]
  d=np.array([float(r['delay_us'])for r in rowsq[:5]])
  u=np.array([float(r['freq_hz'])for r in rowsq])
  assert max(abs(d))<58 and max(abs(d))>29
  assert len(u)==34 and max(abs(u[:5]))>7 and max(abs(u))<9.5
  v=np.r_[u[:5],u[-1]]
  print(q,'freq pair-only minimax',np.ptp(v)/2,'all-bursts minimax',np.ptp(u)/2,'all-call mean',u[5:].mean(),'last',u[-1],'offset interval',-7-min(v),7-max(v))
 contacts={'primary':[r for r in rows('mapped')if r['sec']=='120'],'selected':rows('bankmap')}
 for group,c in contacts.items():
  assert len(c)==(286 if group=='primary' else 36)
  assert len(set((r['i'],r['mode'],r.get('change'))for r in c))==len(c)
  print(group,'water contacts',len(c),'distinct seeds',len(set(r['i']for r in c)), 'times',min(float(r['time']) for r in c),max(float(r['time'])for r in c))
  for r in c:
   assert k(r)==k(seeds[int(r['i'])])and r['sec']==seeds[int(r['i'])]['sec']=='120'
   assert abs(float(r['height']))<.001 and r['passed']=='1'
   assert float(r['CAS'])<=330.002 and float(r['time'])>88.557
  if group=='selected':
   for r in [x for x in c if x['change']=='0']:
    p=next(x for x in contacts['primary'] if x['i']==r['i'] and x['mode']==r['mode'])
    assert p['lon']==r['lon'] and p['lat']==r['lat']
 with open('rebuilt.csv','w')as f:
  out=csv.writer(f);out.writerow('sample cutoff tol flow method n_total n_sufficient image_blank outside_ATSB hard_deadline'.split())
  for group,cc in contacts.items():
   for tol in [29,29.01]:
    for a in ('1','0.97','0.94'):
     for method in ('smooth','local','both','curve','distance','all'):
      ok=[]
      for r in cc:
       hits=[]
       for sm in ('0','1'):
        key=(k(r),sm);e=early[key];fuel=fuels[key];extra=stress[key+(a,)]
        if max(abs(float(e[v]))for v in ('first','second'))>tol:continue
        if max(abs(float(e[v]))for v in ('freq1','freq2','allcall'))>7:continue
        x={'smooth':float(extra['smooth']),'local':float(extra['linear']),'curve':float(extra['curve']),'distance':float(extra['distance'])}
        for v in ('smooth','local'):
         assert abs(x[v]-float(fuel[v+{'1':'','0.97':'97','0.94':'94'}[a]]))<.001
        x['all']=min(x.values());x['both']=min(x['smooth'],x['local'])
        if x[method]>=0:hits.append(sm)
       assert len(hits) in (0,2)
       if hits:ok.append(r)
      out.writerow([group,120,tol,a,method,len(cc),len(ok),sum(r['display']=='0'for r in ok),sum(r['atsb']=='0'for r in ok),0])
if __name__=='__main__':main()
