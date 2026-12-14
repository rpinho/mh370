from score import *
def verify():
 rng=np.random.default_rng(90287)
 grid,mask,M,dates=grids()
 off=read_coast()
 D=[r for r in csv.DictReader(open('cases.csv')) if r['native']=='dry']
 assert len(D)==108 and len(set(x['id']for x in D))==12
 db={}
 for i,t,x,y,status,p,a,code in gdp():db[i,t.isoformat()]=(x,y,p,a)
 # Parse fixed packed index from payload one value at a time.
 files={}
 cases=[];cons=[];locations=[]
 for e in D:
  date=dt.datetime.fromisoformat(e['time']);x,y,p,a=db[e['id'],e['time']]
  az,_,r=G.inv(np.full(len(grid),x),np.full(len(grid),y),*grid.T)
  near=r.argmin();idx=np.where(mask,r,np.inf).argmin()
  assert not mask[near] and np.allclose(grid[idx],list(map(float,[e['node_x'],e['node_y']])),rtol=0,atol=1e-6)
  west=grid[idx]
  assert abs(float(e['dist'])-r[idx]/1000)<1e-6
  # Independent exact lookup of time by Gregorian timestamp and raw indices.
  key=e['month'];j=int(e['day'])-1
  assert date.day-1==j and date.strftime('%Y%m')==key
  dxy=[]
  for c in 'uv':
   if c+key not in files:files[c+key]=Path('raw/'+c+key).read_bytes().split(b'Data:\n')[1]
   blob=files[c+key]
   if key=='201409':x0=30;y0=-48;N=921;L=521
   else:x0=53.5;y0=-23;N=L=41
   def val(loc):
    u,v=np.rint((loc-[x0,y0])*10).astype(int)
    return struct.unpack_from('>i',blob,8+4*((j*L+v)*N+u))[0]
   assert val(grid[near])==-32768
   dxy.append(val(west)*.0003051851*21600/1000)
  dxy=np.array(dxy)
  assert np.allclose(dxy,[float(e['wet_x']),float(e['wet_y'])],rtol=0,atol=1e-6)
  dest=G.fwd(x,y,np.degrees(np.arctan2(*dxy)),norm(dxy)*1000)[:2]
  err=G.inv(*dest,*a)[2]/1000
  calc=norm(dxy-np.array([float(e['ex']),float(e['ny'])]))
  assert abs(calc-err)<1e-4
  def crosses(p):
   return off.intersects(sh.LineString([proj.transform(x,y),proj.transform(*p)]))
  cases.append(dict(id=e['id'],time=e['time'],weterr=err,zeroerr=G.inv(x,y,*a)[2]/1000,cellcross=crosses(west),obscross=crosses(a),predcross=crosses(dest)))
  locations.append([x,y]);cons.append(M[key][:,idx]*21.6)
 save('independent',cases)
 print('cross',[(k,sum(v[k]for v in cases))for k in ['cellcross','obscross','predcross']])
 print('geodesic',np.mean([v['weterr']for v in cases]))
 # Synthetic geodesic displacements and rotations.
 starts=np.array(locations)[rng.integers(len(locations),size=5000)]
 vv=rng.uniform(-.7,.7,(5000,2));vel=vv*21.6
 ends=G.fwd(*starts.T,np.degrees(np.arctan2(*vel.T)),1000*norm(vel))[:2]
 y=np.array([dgeo(p,z)for p,z in zip(starts,np.array(ends).T)])
 assert max(norm(y-vel))<1e-7 and np.mean(norm(y+vel))>10
 assert np.max(norm(np.array([dgeo(x,x)for x in starts])))<1.e-8
 assert np.mean(norm(y-vel[rng.permutation(len(vel))]))>5
 print('injection error km',max(norm(y-vel)))
 assert len(D)==len(cases)
 # Independent shifts. Same fractional shift depth for all months. Never zero.
 frac=rng.uniform(size=5000)
 ids=np.array([v['id']for v in D])
 obs=np.array([[float(v['ex']),float(v['ny'])]for v in D])
 losses=[]
 for n,v in enumerate(D):
  c=cons[n];j=int(v['day'])-1;shift=np.floor(frac*(len(c)-1)).astype(int)+1
  k=(j+np.r_[0,shift])%len(c)
  losses.append(norm(c[k]-obs[n]))
 Q=aggregate(ids,np.array(losses)).mean(0)
 print('common shifts',Q[0],Q[1:].mean(),np.quantile(Q[1:],[0,.025,.975,1]),np.mean(Q[1:]<=Q[0]))
 uniq,count=np.unique(Q[1:],return_counts=True)
 save('common',[dict(real=Q[0],shift=z,n=c)for z,c in zip(uniq,count)])
 chosen=[]
 for name,take in [('multiple',np.array([sum(ids==i)>1 for i in ids])),('uncrossed',np.array([not(v['obscross']or v['cellcross'])for v in cases])),('outside',np.array([not v['obscross']for v in cases]))]:
  rows=[]
  for n,v in enumerate(D):
   if not take[n]:continue
   rows.append({k:float(q)if k in ['ex','ny','wet_x','wet_y','prev_x','prev_y','zero_x','zero_y']else q for k,q in v.items()})
  for baseline in ['zero','prev']:chosen.extend(sample_metrics(rows,baseline,name))
 save('validation',chosen)
if __name__=='__main__':verify()
