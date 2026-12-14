from pathlib import Path
top=Path('touch.py').read_text().split('def one(job):')[0]
addition="""
static _Thread_local int policy=0;
static _Thread_local double *changed;
int mode(int x){policy=x;return x;}
"""
branch="""
    if(isnan(s.a[l+2*((a>=.5)+g->nx*(b>=.5))])){
        if(!policy || x<54 || x>57 || y< -22.5 || y> -19.5)return 2;
        *changed+=1.;
        if(policy==1){*u=*v=0;return 0;}
        if(policy==2){
            double best=1e9;int z=-1;
            for(int r=-6;r<=7;r++)for(int c=-6;c<=7;c++){
                int m=l+2*(c+g->nx*r);
                if(!isfinite(s.a[m]))continue;
                double d=(r-b)*(r-b)+(c-a)*(c-a)*.87;
                if(d<best){best=d;z=m;}
            }
            if(z==-1)return 2;
            *u=(1-s.f)*s.a[z]+s.f*s.b[z];*v=(1-s.f)*s.a[z+1]+s.f*s.b[z+1];return 0;
        }
    }
"""
mods="""source=addition+source
source=source.replace('if(isnan(s.a[l+2*((a>=.5)+g->nx*(b>=.5))]))return 2;',branch)
source=source.replace('*u=p/tot;', 'if(tot==0){*u=*v=0;return 0;}*u=p/tot;')
source=source.replace('if(r[3]!=0)continue;', 'if(r[3]!=0)continue;changed=events+6*n+i;')
assert 'changed=events' in source and '*changed+=1' in source
"""
top=top.replace('with tempfile.TemporaryDirectory',mods+'with tempfile.TemporaryDirectory').replace('def run(field,wind,seed,x,days=508,diff=100):','def run(field,wind,seed,x,days=508,diff=100,policy=0):\n assert seg.mode(policy)==policy').replace('v=np.full((n,6),-1.)','buf=np.zeros(7*n);v=buf[:6*n].reshape(n,6);v[:]=-1').replace('return r,v','return r,np.column_stack([v,buf[6*n:]])')
# Restrict nearest-neighbor scans to array bounds including synthetic controls.
branch=branch.replace('int m=l+2*(c+g->nx*r);','if(j+r<0||j+r>=g->ny||i+c<0||i+c>=g->nx)continue; int m=l+2*(c+g->nx*r);')
exec(top)
def lab():
 n=4096;rng=np.random.default_rng(100)
 x=np.column_stack([rng.uniform(54.70,54.75,n),rng.uniform(-21.2,-21.08,n)])
 xx=np.linspace(53,58,51);yy=np.linspace(-23,-19,41)
 vals=np.zeros((2,41,51,2));vals[...,0]=2.5;vals[:,:,17:19,:]=np.nan
 field=Grid(xx,yy,np.array([-1.,10.]),vals)
 for p in range(4):
  r,v=run(field,winds['v6'],65,x,1,0,p)
  assert np.all((v[:,1]==1)==(p==2))and np.all((v[:,6]>0)==(p>0))
  assert np.all((r[:,3]==2)==(p==0))
  r,v=run(field,winds['v6'],65,x+[0,1.75],1,0,p)
  assert np.all(r[:,3]==2)and not v[:,6].any()
 print('dry band and exterior controls passed')
lab()
reference={(r['grid'],int(r['seed']),r['site']):r for r in rows('touch.csv')if r['wind']=='v6'}
def one(job):
 label,seed=job;field=sets[label];n=2048
 rng=np.random.default_rng(seed+7)
 angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
 result=[]
 for site,(x,y)in list(origins().items())[:2]:
  xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
  for p,name in enumerate(['base','zero','nearest','corner']):
   r,v=run(field,winds['v6'],seed,xy,policy=p)
   if p==0:
    assert hashlib.sha256(r.tobytes()).hexdigest()==expected[label,seed,site,'v6']
    assert hashlib.sha256(v[:,:6].tobytes()).hexdigest()==reference[label,seed,site]['sha256']
    a,b=r,v
   same=v[:,6]==0
   assert np.array_equal(a[same],r[same]) and np.array_equal(b[same],v[same])
   if p:assert np.all(a[~same,3]==2)
   first=v[:,1]==1;dry=r[:,3]==2;end=111.195*np.hypot((r[:,0]-55.5)*np.cos(np.radians((r[:,1]-21.1)/2)),r[:,1]+21.1)
   assert np.all(first[b[:,1]==1])
   result.append([label,seed,site,name,n,(~same).sum(),(r[:,4]<=100).sum(),first.sum(),(first&(v[:,0]>418)).sum(),(v[:,4]>=0).sum(),(dry&(end<=100)&(v[:,0]<0)).sum(),((b[:,1]!=1)&first).sum(),hashlib.sha256(v.tobytes()).hexdigest()])
 print(label,seed,flush=True)
 return result
with ThreadPoolExecutor(6)as ex:table=[r for block in ex.map(one,[(name,seed)for seed in range(115001,115017)for name in sets])for r in block]
head='n switched near first late anytouch dryNearNoTouch added'
save('censor','grid seed site policy '+head+' sha256',table)
out=[];effects=[];draw=np.random.default_rng(139).integers(16,size=(65536,16))
for name in sets:
 for tag in ['base','zero','nearest','corner']:
  raw=[]
  for site in ['A','SE']:
   m=np.array([r[4:-1] for r in table if r[0]==name and r[2:4]==[site,tag]])
   assert m.shape==(16,8)
   out.append([name,tag,site,*m.sum(0)])
   raw.append(m[:,3]/2048)
  d=raw[1]-raw[0]
  effects.append([name,tag,d.mean(),*np.quantile(d[draw].mean(1),[.025,.975]),(d>0).sum()])
save('censorsummary','grid policy site '+head,out)
save('censoreffects','grid policy SEminusA lo hi npos',effects)
