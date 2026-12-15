from trajectory import *
# Post hoc. Replay all 12 contacts and the separately flagged deep-tow example.
ct=list(csv.DictReader(open('points.csv')))
ct.append(dict(name='screen',lon=92.2994706,lat=-35.6763443))
p=np.array([(float(r['lon']),float(r['lat'])) for r in ct])
names=[r['name'] for r in ct]
winds0=[0,.012,.03]
def test():
 a=np.repeat(p,3,axis=0)
 w=np.tile(winds0,len(p))
 b=run(a,w)
 key=(sc==4)&(level==5)
 inv=run(np.repeat(coords[key],3,axis=0),np.tile(winds0,key.sum()),end,start).reshape(-1,3,2)
 median=np.median(inv,axis=0);print('medians',median)
 d=dist(p[:,None,:],median[None,:,:])
 ds=dist(b[:,None,:],coords[None,key,:])
 near=measure(b)
 with open('overlap.csv','w') as f:
  wri=csv.writer(f)
  wri.writerow('name windage distance_to_backward_median_km min_scene4_best_km max_scene4_best_km nearest_all_km nearest_best_km'.split())
  for s,row in zip(np.repeat(names,3),np.column_stack((w,d.ravel(),ds.min(axis=1),ds.max(axis=1),near[:,:2]))):
   wri.writerow([s,*row.round(4)])
 # Screen robustness to drifting object type and timing. No selection inferred from this sweep.
 fs=np.unique(np.r_[np.arange(0,.0301,.001),winds0].round(5))
 inputs=np.repeat(coords[key],len(fs),axis=0);wf=np.tile(fs,key.sum())
 with open('sensitivity.csv','w') as f:
  wr=csv.writer(f);wr.writerow(['start_hour','end_hour','windage','median_lon','median_lat','best','distance_km','next','next_km',*names])
  for t0,t1 in [(start,end),(start,end-2),(start,end+2),(1,end)]:
   q=run(inputs,wf,t1,t0)
   med=np.median(q.reshape(-1,len(fs),2),axis=0)
   for m,l in zip(med,fs):
    r=dist(p,m);i,j=r.argsort()[:2]
    wr.writerow([round(t0,5),t1,l,*m.round(6),names[i],round(r[i],3),names[j],round(r[j],3),*r.round(3)])
test()
