from official import *
exec(Path('evidence.py').read_text().split('\nout=[]')[0])
P=Path('../contact'+Path.cwd().name)
hashes=[];files=[];hits=[]
for seed in range(16):
 for l,target in [('event',files),('position',hits)]:
  f=P/f'{l}{seed}.npy';hashes.append([f.name,hashlib.sha256(f.read_bytes()).hexdigest()]);target.append(np.load(f,mmap_mode='r'))
save('contacthashes','file sha256',hashes)
raster=np.fromfile('../../flapcoastgeo/src/coast.bin',dtype='<f4').reshape(1401,1961)
coast=RegularGridInterpolator((np.linspace(-37,-2,1401),np.linspace(17,66,1961)),raster)
events=[];summaryall=[];controls=[];powers=[];post=[]
for t,model in enumerate(cases):
 ref=make(np.array([np.load(f'../shoresrc/event{s}.npy')[t,4] for s in range(16)])[:,None])
 for j,retention in enumerate([1.,.5,.15]):
  data=np.array([v[t,j]for v in files]);pos=np.array([v[t,j]for v in hits])
  code=data[...,0];keep=((code>=0)&(code<7))|(code==8)
  dist=abs(coast(pos[keep]))
  assert max(dist)<2.11
  events.append([model,retention,code.size,*[(code==u).sum()for u in range(-1,9)],np.max(dist),np.mean(dist)])
  for label,block in [('all',data),('first',data[:8]),('second',data[8:])]:
   k=make(block[:,None])
   for panel in ['ten_mix','three_mix','early_mix','original']:
    obs=catalog[panel];p=i.compute_posterior(k,obs).posterior
    old=i.compute_posterior(ref,obs).posterior
    summaryall.append([model,retention,label,panel,*summary(p),(p-old)@c.ARC_LATS,np.sum(abs(p-old))/2])
    if label=='all':post.append([model,retention,panel,*p])
   if label!='all':continue
   tab=calibrated(k)
   for name in ['three_mix','ten_mix']:
    rng=np.random.default_rng(49115)
    obs=catalog[name];realval=real(obs,tab)
    inj,ctrl=draw(obs,tab);thresh=np.quantile(ctrl,.95)
    controls.append([model,retention,name,np.exp(realval[0]),len(realval),np.mean(realval>=realval[0]),len(ctrl),np.mean(ctrl>=realval[0]),np.mean(inj>=thresh),np.median(inj),np.median(ctrl)])
  print(model,retention,max(dist))
save('contactevents','model retention total active '+' '.join(c.REGION_NAMES)+' exit other_coast max_distance mean_distance',events)
save('contactsummary','model retention block panel mean mode log10_345_vs_38 mass345_36 shift_vs_box_all tv_vs_box_all',summaryall)
save('contactcontrol','model retention panel ratio orders perm_ge simulations separate_ge recovery median_log_common median_log_separate',controls)
save('contactpost','model retention panel '+' '.join(map(str,c.ARC_LATS)),post)
