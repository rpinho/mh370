from hycom import *
def run():
 frames=[];logs=[]
 for a,b,url in urls():
  p=Path('data')/f'h{a}';u=decode(p.read_bytes(),b-a)
  frames.append(u);logs.append([a,b-1,url,hashlib.sha256(p.read_bytes()).hexdigest()])
 save('hycom_sources','start end url sha256',logs)
 T=tm[first:last];xx=lon[i:k+1];yy=lat[j:l+1];V=np.concatenate(frames)
 assert np.array_equal(np.isnan(V[:,:,:, :,0]),np.isnan(V[:,:,:,:,1]))
 assert np.array_equal(np.isnan(V),np.broadcast_to(np.isnan(V[0]),V.shape))
 assert 'hours since 2000-01-01 00:00:00' in Path('hycom.das').read_text()
 raw=list(csv.DictReader(open('../../flapgauge/src/fncm_firstbin.csv')))
 a=[r for r in raw if r['good']=='1'and abs(float(r['depth_m'])-52.34)<.01]
 def col(k):return np.array([float(r[k]) for r in a])
 t=np.array([(dt.datetime.fromisoformat(r['time'])-dt.datetime(2014,11,1,tzinfo=dt.timezone.utc)).total_seconds()/86400 for r in a])
 x,y=col('longitude'),col('latitude');obs=np.column_stack([col('ew_ms'),col('ns_ms')])
 local=col('local')==1
 seeds=np.random.default_rng(221)
 pos=np.c_[t,np.full(len(x),52.34),y,x]
 axes=(T,depth[14:16],yy,xx)
 def predict(data,query):
  # Strict mask requires all 16 spatiotemporal-depth vertices at once.
  val=RGI(axes,data)(query)
  loc=[np.searchsorted(axis,z,side='right')-1 for axis,z in zip(axes,query.T)]
  frac=[(z-axis[idx])/(axis[idx+1]-axis[idx])for axis,idx,z in zip(axes,loc,query.T)]
  check=np.zeros_like(val)
  for B in np.ndindex(2,2,2,2):
   weights=np.prod([r if b else 1-r for r,b in zip(frac,B)],0)
   check+=data[tuple(z+b for z,b in zip(loc,B))]*weights[:,None]
  assert np.allclose(val,check,atol=1e-10,rtol=0,equal_nan=True)
  return val
 sample=np.column_stack([seeds.uniform(z[0],z[-1],4096)for z in axes])
 planted=seeds.normal(size=(4,2))
 def truth(q):return np.einsum('...j,jk->...k',q,planted)
 # Separable test fields conserve memory.
 a0,a1,a2,a3=np.ix_(*axes)
 signal=sum(z[...,None]*p for z,p in zip([a0,a1,a2,a3],planted))
 res=predict(signal,sample)
 assert abs(res-truth(sample)).max()<1e-10 and np.sum(norm(res-truth(sample)[seeds.permutation(len(res))])<.05)<10
 U=field();options={}
 for tag,ds,step in [('BRAN',1,1),('sparse',4,3),('HYCOM',0,0)]:
  options[tag]=np.stack([interp(U,t+d,x,y,52.34,ds,step) if ds else predict(V,pos+[d,0,0,0])for d in range(-7,8)])
 bins=np.floor((x-48)*10).astype(int);bins[local]+=100
 def bybin(sel,arr):
  return np.stack([arr[sel&(bins==b)].mean(0)for b in np.unique(bins[sel])])
 summary=[];detail=[]
 for panel,tags in [('daily',['BRAN','HYCOM']),('bothgrids',list(options))]:
  common=np.logical_and.reduce([np.isfinite(options[k]).all((0,2))for k in tags])
  for label,where in [('near',local),('outside',~local)]:
   sel=common&where
   for tag in tags:
    model=options[tag][7]
    for weighted in ['profiles','segments']:
     ag=lambda z:bybin(sel,z)if weighted=='segments'else z[sel]
     o=ag(obs);v=ag(model);e=v-o
     qs=[norm(ag(r)-o).mean()for r in options[tag]]
     centered=norm((v-v.mean(0))-(o-o.mean(0))).mean()
     ref=norm(o-o.mean(0)).mean()
     summary.append([panel,label,tag,weighted,len(v),*np.mean(o,0),*np.mean(v,0),*e.mean(0),norm(o).mean(),norm(e).mean(),centered,ref,np.mean(np.sign(o[:,0])==np.sign(v[:,0])),np.median(np.delete(qs,7)),sum(np.delete(qs,7)<=qs[7])])
     if weighted=='segments':
      for b,m,r in zip(np.unique(bins[sel]),v,o):
       s=sel&(bins==b);detail.append([panel,label,tag,b,sum(s),x[s].mean(),y[s].mean(),*m,*r,*np.mean((model-obs)[s],0),norm((model-obs)[s]-(model-obs)[s].mean(0)).mean()])
 save('common','panel section model weight n oe on me mn err_e err_n zero error centered centered_null east_agree shift_median shifts_ge_skill',summary)
 save('segments','panel section model bin profiles lon lat me mn oe on err_e err_n centered',detail)
 print('passed 4096 interpolation controls. Common profiles near, outside',[(k,int((np.isfinite(z[7,:,0])&local).sum()),int((np.isfinite(z[7,:,0])&~local).sum()))for k,z in options.items()])
if __name__=='__main__':run()
