from pathlib import Path
prefix=Path('censor.py').read_text().split('def lab():')[0]
addition2="""
static _Thread_local int kind=0;
int way(int value){kind=value;return value;}
void total(float dummy,double f,double g,double wx,double wy,double *u,double *v){
 double theta=kind==3?20*DEG:16*DEG,wind=hypot(f,g),wave=hypot(wx,wy);
 double a=wx,b=wy;
 if(kind==4||wave==0){a=f;b=g;}
 double n=hypot(a,b);
 if(n==0){*u=wx;*v=wy;return;}
 *u=(wave+.1)*(cos(theta)*a-sin(theta)*b)/n;
 *v=(wave+.1)*(sin(theta)*a+cos(theta)*b)/n;
}
"""
mods2="""
source=source.replace('static int flow(',addition2+'static int flow(')
source=source.replace('u+=wc*wx-ws*wy;v+=wc*wy+ws*wx;', '''if(kind>=2){
          double a,b;total(0,f,g,wx,wy,&a,&b);u+=a;v+=b;ec=0;es=0;
        }else{u+=wc*wx-ws*wy;v+=wc*wy+ws*wx;}''')
"""
prefix=prefix.replace('exec(top)',"""top=top.replace('with tempfile.TemporaryDirectory',mods2+'with tempfile.TemporaryDirectory').replace('policy=0):','policy=0,kind=0):').replace('assert seg.mode(policy)==policy','assert seg.mode(policy)==policy and seg.way(kind)==kind').replace('0,20,.1 if diff else 0,20,0,1,2','0,20,.1 if diff else 0,(10 if kind==1 else 20),0,1,2')
exec(top)""")
exec(prefix)
assert 'total(0,f,g' in source
seg.total.argtypes=[c.c_float,F,F,F,F,DP,DP];seg.total.restype=None
rng=np.random.default_rng(11342)
for k in [2,3,4]:
 assert seg.way(k)==k
 for j,(f,g,wx,wy) in enumerate(rng.normal(size=(4096,4))):
  if j%20==0:f=g=0
  if j%21==0:wx=wy=0
  wind=complex(f,g);wave=complex(wx,wy);axis=wind if k==4 or wave==0 else wave
  expectedvec=(abs(wave)+.1)*np.exp(1j*(np.angle(axis)+np.radians(20 if k==3 else 16))) if axis else wave
  u=F();v=F();seg.total(0,f,g,wx,wy,c.byref(u),c.byref(v))
  assert abs(complex(u.value,v.value)-expectedvec)<1e-12
print('12288 rotations including calm cases passed')
prior={(r['grid'],int(r['seed']),r['site'],r['policy']):r['sha256']for r in rows('censor.csv')}
rules=['extra20','extra10','wave16','wave20','wind16']
def one(job):
 label,seed=job;field=sets[label];n=2048
 rng=np.random.default_rng(seed+7)
 angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
 result=[]
 for site,(x,y)in list(origins().items())[:2]:
  xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
  for k,rule in enumerate(rules):
   for p,policy in [(0,'base'),(2,'nearest')]:
    r,v=run(field,winds['v6'],seed,xy,policy=p,kind=k)
    h=hashlib.sha256(v.tobytes()).hexdigest()
    if k==0:assert h==prior[label,seed,site,policy]
    first=v[:,1]==1;dry=r[:,3]==2;end=111.195*np.hypot((r[:,0]-55.5)*np.cos(np.radians((r[:,1]-21.1)/2)),r[:,1]+21.1)
    if not p:a,b=r,v
    else:
     same=v[:,6]==0
     assert np.array_equal(a[same],r[same])and np.array_equal(b[same],v[same])
    result.append([label,seed,site,rule,policy,n,(r[:,4]<=100).sum(),first.sum(),(first&(v[:,0]>418)).sum(),(v[:,4]>=0).sum(),(dry&(end<=100)&(v[:,0]<0)).sum(),(r[:,7]<=100).sum(),h])
 print(label,seed,flush=True)
 return result
with ThreadPoolExecutor(6)as ex:table=[r for block in ex.map(one,[(name,seed)for seed in range(115001,115017)for name in sets])for r in block]
save('vectors','grid seed site rule policy n near first late any drynear east sha256',table)
out=[];draw=np.random.default_rng(139).integers(16,size=(65536,16))
for name in sets:
 for tag in rules:
  for policy in ['base','nearest']:
   m=np.array([[r[5:-1]for r in table if r[0]==name and r[2:5]==[site,tag,policy]]for site in ['A','SE']])
   assert m.shape==(2,16,7)
   for j,metric in enumerate(['n','near','first','late','any','drynear','east']):
    d=(m[1,:,j]-m[0,:,j])/2048
    out.append([name,tag,policy,metric,*m[:,:,j].sum(1),d.mean(),*np.quantile(d[draw].mean(1),[.025,.975]),(d>0).sum()])
save('vectorcompare','grid rule policy metric A SE SEminusA lo hi npos',out)
