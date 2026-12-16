from burn import *
from transfer import *
from pyproj import Geod
g=Geod(ellps='WGS84')
p=dict(np.load('master_posteriors_2d.npz'));grid=dict(np.load('grid_2d_coverage_pod.npz'))
native=np.load('results.npz')['pod_native']
lat=p['lat_centers'];off=p['off_centers']
s6=json.load(open('study6.json'));drift,ensemble=load_drift_sst_likelihood(s6,lat)
def norm(a):return a/np.sum(a)
log=np.array(s6['sensitivity_grid']['advected_soda']['lag14d_sig1.0C']['joint']['A_soda_synoptic']['log_likelihood'])
alt=norm(np.exp(np.interp(lat,s6['metadata']['arc_lats'][::-1],log[::-1])-log.max()))
runs=[{k:float(v)for k,v in r.items()}for r in csv.DictReader(open('runs.csv'))]
assert len(runs)==500 and all(q['j']==j and q['source']==allrows[j]['fuel_margin_kg']for j,q in enumerate(runs))
def dataset(stock,step,method='delta'):
 def margin(j):
  x=runs[j]
  if method=='replace':return x[stock]
  return x['source']+(x[stock]-x['hub'])
 data=[x|{'fuel_margin_kg':margin(j)} for j,x in enumerate(allrows)]
 return dict(sweep_results=data[:7*(1+round(80/step))],target_latitude_audit=data[455:])
def raw(data,width):
 # Reconstruct absolute weight by interpolation (Study 14 returns normalized arrays).
 counts=[];altitudes=sorted(set(x['fl_cmd']for x in data['sweep_results']))
 for fl in altitudes:
  samples=[(x['lat_arc7'],x)for x in data['sweep_results']if x['fl_cmd']==fl]
  edge=max(a for a,b in samples)
  samples.extend((x['target_lat'],x) for x in data['target_latitude_audit'] if x['fl']==fl and x['target_lat']>edge+.15)
  samples.sort(key=lambda a:a[0])
  l=np.array([q[0]for q in samples]);assert np.all(np.diff(l)>0)
  def interp(k):
   z=[x[k] for a,x in samples]
   v=np.interp(lat,l,z)
   if k=='bto_chi2':v+=np.maximum(0,lat-l[-1])*max(0,(z[-1]-z[-2])/(l[-1]-l[-2]))
   return v
  counts.append(np.exp(-.5*(interp('bto_chi2')+interp('bfo_chi2')+(interp('fuel_margin_kg')/width)**2)))
 return np.array(counts)
def post(flight,model,weather,pod):
 prob,_=gaussian_bin_probs(p['off_edges'],45 if model==3 else 10)
 prior=np.outer(norm(flight*weather),prob)
 posterior=norm(prior*(1-pod))
 return prior,posterior
def peak(x):return np.unravel_index(x.argmax(),x.shape)
def distance(a,b):
 return g.inv(*[grid[k][j]for j in [a,b]for k in ['cell_lon','cell_lat']])[2]/1000
def rank(x,a):return 1+np.sum(x>x[a])
def main():
 summary=[];details=[]
 for step in steps:
  for kind,width,method,weather,mask in [('reference',1000,'delta',drift,p['pod_eff']),('direct',1000,'replace',drift,p['pod_eff']),('log',1000,'delta',alt,p['pod_eff']),('native',1000,'delta',drift,native),('tight',500,'delta',drift,p['pod_eff']),('wide',1500,'delta',drift,p['pod_eff']),('ensemble',1000,'delta',ensemble,p['pod_eff'])]:
   ref={}
   for stock in stocks:
    data=dataset(stock,step,method)
    a,b,_=compute_flight_likelihood_regimes(data,lat,width)
    byfl=raw(data,width);u=byfl.mean(axis=0)
    np.testing.assert_allclose(norm(u),a,atol=2.e-15,rtol=1.e-12)
    for m,f in [(1,a),(2,b),(3,b)]:
     pre,q=post(f,m,weather,mask)
     x=peak(q);i,j=x
     if stock=='hub':
      ref[m]=(q,u.copy(),f.copy())
      if step==20 and kind=='reference':
       for name,arr in [('prior',pre),('post',q)]:np.testing.assert_allclose(arr,p['r%d_%s'%(m,name)],rtol=1e-12,atol=1e-14)
     y,raw0,f0=ref[m];was=peak(y);published=peak(p['r%d_post'%m])
     def top10(v):return set(np.argsort(-v.ravel())[:10])
     item=dict(step=step,kind=kind,stock=stock,m=m,flight_peak=lat[f.argmax()],flight_mean=f@lat,pre_mean=pre.sum(1)@lat,post_mean=q.sum(1)@lat,latitude=lat[i],offset=off[j],cell_lat=grid['cell_lat'][x],cell_lon=grid['cell_lon'][x],share=q[x],rank_previous=rank(q,was),rank_published=rank(q,published),km=distance(x,was),tv_post=abs(q-y).sum()/2,tv_flight=abs(f-f0).sum()/2,shared=len(top10(q)&top10(y)),mass34_36=q[36:44].sum(),mass37_39=q[48:56].sum(),miss=(pre*(1-mask)).sum())
     if m==1:
      item.update(raw=u.sum(),raw_ratio=u.sum()/raw0.sum(),raw_drift_ratio=(u@weather)/(raw0@weather),fl=sorted(set(r['fl_cmd']for r in data['sweep_results']))[byfl[:,i].argmax()],fl_share=byfl[:,i].max()/byfl[:,i].sum())
     summary.append(item)
     if kind=='reference':
      for h in range(len(lat)):details.append(dict(step=step,stock=stock,m=m,lat=lat[h],weight=u[h] if m==1 else '',flight=f[h],prior=pre[h].sum(),post=q[h].sum()))
      if step in (20,1.25) and stock in ['hub','boeing','free','replay']:print(step,stock,m,*np.round([item[k]for k in ['flight_peak','post_mean','latitude','offset','share','rank_previous','rank_published','km','tv_post','shared','mass34_36','mass37_39']],5),round(item.get('raw_ratio',0),3))
 wr('summary',summary);wr('detail',details)
if __name__=='__main__':main()
