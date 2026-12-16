from geometry import *
from scipy.special import ndtr
def read(n):return list(csv.DictReader(open(n+'.csv')))
excluded=np.array([float(q['fraction'])for q in read('support')]).reshape(60,16)
heights=[0,10000,20000,30000,40000]
def offset(mu,std):
 q=np.diff(ndtr((p['off_edges']-np.asarray(mu)[...,None])/std),axis=-1)
 return q/q.sum(axis=-1,keepdims=True)
def priors(step,stock,m):
 z=dataset(stock,step);a,b,_=compute_flight_likelihood_regimes(z,lat)
 f=a if m==1 else b;sd=45 if m==3 else 10
 l=norm(f*drift)
 pri={'hub':np.outer(l,offset(0.,sd))}
 for h in heights:
  mu=sgn(lat,curve(lat,h))
  pri['h%d'%h]=l[:,None]*offset(mu,sd)
 if m==1:
  weights=raw(z,1000)
  levels=sorted(set(r['fl_cmd']for r in z['sweep_results']))
  w=weights/np.maximum(weights.sum(0),1e-300)
  means=[];paths=[];bracket=[]
  for fl in levels:
   shift=sgn(lat,curve(lat,100*fl))
   means.append(shift)
   q=sorted((r['lat_arc7'],r['lon_arc7'])for r in z['sweep_results']if r['fl_cmd']==fl)
   a,b=np.array(q).T
   valid=(lat>=a.min())&(lat<=a.max())
   bracket.append(valid)
   paths.append(np.where(valid,sgn(lat,np.interp(lat,a,b)),shift))
  w[:,w.sum(0)==0]=1/len(levels)
  for tag,mu in [('level',means),('path',paths)]:
   pri[tag]=l[:,None]*(w[:,:,None]*offset(mu,sd)).sum(0)
  assert (l*w*(1-np.array(bracket))).sum()<.02
 for v in pri.values():np.testing.assert_allclose(v.sum(1),l,atol=1e-14)
 return pri
def stats(prior,base,mask,original=None):
 if original is None:original=mask
 q=norm(prior*(1-mask));z=norm(base*(1-original))
 x=peak(q);y=peak(z)
 def top(v):return set(np.argsort(-v.ravel())[:10])
 return dict(lat=lat[x[0]],offset=off[x[1]],peak=q[x],latmean=lat@q.sum(1),offmean=off@q.sum(0),km=distance(x,y),tv=abs(q-z).sum()/2,common=len(top(q)&top(z)),oldrank=rank(q,y),miss=(prior*(1-mask)).sum(),oldmiss=(base*(1-original)).sum(),north=q[36:44].sum(),south=q[48:56].sum(),missing=(prior*excluded).sum())
def run():
 out=[];cells=[]
 for step,stock in [(20,'hub'),(1.25,'hub'),(1.25,'boeing')]:
  for m in [1,2,3]:
   family=priors(step,stock,m)
   if step==20:np.testing.assert_allclose(family['hub'],p['r%d_prior'%m],atol=1e-14)
   for label,prior in family.items():
    base=family['hub']
    for name,mask in [('published',p['pod_eff']),('native',native)]:
     s=stats(prior,base,mask)
     out.append(dict(step=step,stock=stock,m=m,case=label,mask=name,**s))
     if name=='published'and ((m==1 and label in ['hub','level','path'])or (m>1 and step==20 and label in ['hub','h0','h40000'])):print(step,stock,m,label,*np.round([s[k]for k in ['lat','offset','km','peak','tv','common','miss','oldrank']],5))
     if step==20 and name=='published'and label=='hub':
      for opt,pod in [('outside_no_detection',mask*(1-excluded)),('outside_perfect_detection',mask*(1-excluded)+excluded)]:
       cells.append(dict(m=m,case=opt,**stats(prior,base,pod,mask)))
 wr('offsets',out);wr('outside',cells)
if __name__=='__main__':run()
