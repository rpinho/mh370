from inputs import *
rng=np.random.default_rng(130709)
def crossing(a,b):
 a,b=np.broadcast_arrays(np.array(a,float),np.array(b,float))
 return np.divide(-a,b-a,out=np.full_like(a,np.nan),where=(a*b<0))
r=rng.uniform(.001,.999,4096)
scale=rng.uniform(.1,20,len(r))*rng.choice([-1,1],len(r))
assert np.max(abs(crossing(-r*scale,(1-r)*scale)-r))<1e-13
assert np.isnan(crossing(-r*scale,-(1-r)*scale)).all()
# Check attainable pair bounds against constructed marginals and mixtures
x,y,t=rng.uniform(0,1,(3,4096))
lo=np.maximum(0,x+y-1);hi=np.minimum(x,y)
for z in [lo,hi,x*y,(1-t)*lo+t*hi]:
 m=np.stack([z,x-z,y-z,1-x-y+z])
 assert m.min()>-1e-14 and np.max(abs(m.sum(0)-1))<1e-14
 assert np.allclose(m[0]+m[1],x) and np.allclose(m[0]+m[2],y)
print('4096 planted crossings, 4096 same-sign controls and 4096 random joint detection tables passed')
windows={}
for row in csv.DictReader(open('../../markleverage/src/windows.csv')):
 if row['window'] in ['strip_flip','full_common','broad_common']:
  i,j,width=map(int,[row['i'],row['j'],row['side_nm']]);k=width//2
  windows[str(width)]=(slice(i,i+k),slice(j,j+k))
ref={(r['drift'],r['mask']):r for r in csv.DictReader(open('../../markalong/src/effects.csv')) if [r[x] for x in ['design','sign','model','rat','mix']]==['paired','both','joint','0.25','0.25']}
pairs=load('paired')
def flight(p):
 q=scatter(shifted(p['along_ne_nm']),binids(p['across_nm']))/len(p)
 return .75*spiral+.25*q
priors={(bank,d):.75*g.normal(flight(p)*L)+.25*g.normal(B*L)for bank,p in [('both',pairs),('positive',pairs[::2]),('negative',pairs[1::2])]for d,L in modes.items()}
z=np.load('../../markalltiles/src/terrain.npy',mmap_mode='r')
def score(a,b,c,mode):
 if mode=='independent':return (1-a)*(1-b)*(1-c)
 if mode=='nested_pair':return (1-np.maximum(a,b))*(1-c)
 if mode=='separate_pair':return np.maximum(0,1-a-b)*(1-c)
 if mode=='nested_all':return 1-np.maximum(np.maximum(a,b),c)
 raise ValueError(mode)
def calculate(layer,mode):
 outputs={key:np.empty(g.x.shape) for key in ['strip','outline','plus']}
 for a in range(0,430,50):
  ix=slice(a,a+50)
  slope,old,strip,outline,near=z[:,ix].astype(float)
  if layer!='overview' and a<=210<a+50:
   key='16' if layer=='hybrid16' else '22'
   region,col=windows[key]
   assert a<=region.start<region.stop<=a+50
   st=slice(region.start-a,region.stop-a)
   if layer=='hybrid16':old[st,col]=np.load('observed.npy')[:4].any(0)
   else:old[st,col]=np.load('full22.npy')
  mid=np.nan_to_num(slope)
  old*=.9/(1+np.exp((mid-15)/3.5))
  near*=.90/(1+np.exp((mid-18)/4))
  repeat=.85/(1+np.exp((mid-18)/4))
  for name,field in [('strip',strip),('outline',outline),('plus',np.maximum(strip,outline))]:
   outputs[name][ix]=score(old,repeat*field,near,mode).mean(2)
 for name,win in windows.items():
  outputs[name]=outputs['strip'].copy()
  outputs[name][win]=outputs['outline'][win]
 return outputs
results=[];comparison=[]
for layer in ['overview','hybrid16']+(['native22'] if Path('full22.npy').is_file() else []):
 allm={mode:calculate(layer,mode) for mode in ['independent','nested_pair','separate_pair','nested_all']}
 for (b,d),p in priors.items():
  for mode,m in allm.items():
   primary=p*m['strip']
   for win,v in m.items():
    field=p*v
    def gap(q):return q[N].sum()-q[S].sum()
    den=field.sum()
    ps=field[S].sum()/den;pn=field[N].sum()/den
    frac=crossing(gap(primary),gap(field)).item()
    if layer=='overview' and mode=='independent' and b=='both' and win in ['strip','outline']:
     assert max(abs(ps-float(ref[d,win]['south'])),abs(pn-float(ref[d,win]['north'])))<1e-12
    if np.isfinite(frac):
     assert abs(gap(primary*(1-frac)+field*frac))<1e-13
    if layer=='overview' and mode=='independent' and b=='both' and d=='all' and win in windows:
     expected={'16':.18799505955,'22':1.11293343437,'32':2.2889186144}
     assert abs((pn-ps)*100-expected[win])<1e-9
    results.append([layer,b,d,mode,win,ps,pn,(pn-ps)*100,frac,den])
    if mode=='independent':
     other=allm['nested_pair']
     h=crossing(gap(field),gap(p*other[win])).item()
     h2=crossing(gap(field),gap(p*(m['strip']+other[win]-other['strip']))).item()
     comparison.append([layer,b,d,win,h,h2])
     if layer=='overview' and b=='both' and d=='all':
      print(win,'fraction switch to tie',frac,'joint dependence to tie all, incremental',h,h2)
    if b=='both' and d=='all':print(layer,mode,win,round((pn-ps)*100,5))
write('regions','layer bank drift dependence window south north gap_pp switch_to_tie denominator',results)
write('threshold','layer bank drift window all_to_nested added_to_nested',comparison)
