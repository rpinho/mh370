from end import *
def test():
 a=s.fit(f.table)
 states={(z['site'],z['cal']):{k:float(z[k])for k in ['x','y','kt','hdg','h']}for z in e.read(root/'longwidth/states.csv')}
 rr=[dict(r,wind=r['cal'],family='prior')for r in e.read(root/'uniformfit/results.csv')if r['mode']=='timings']
 rr+=[dict(r,family='light')for r in e.read(root/'lightbend/epochs.csv')if int(r['bend'])==9000]
 baseline={(r['family'],r['km'],r['wind']):r for r in e.read('totals.csv') if r['step']=='2' and r['mode']=='air'}
 out=[]
 for r in rr:
  if r['wind']=='ERA5':continue
  k=r['family'],r['site'],r['wind']
  p,miss=path(r,states[r['site'],r['wind']],2.,'air')
  frac=f.evalpath(p)['frac']
  for rate in [-3,-2,-1,0,1]:
   factor=1+rate/100
   q=f.F-f.Z*np.expm1(f.L*frac*factor)
   w=f.F-s.trajectory(a,p,factor=factor)
   if rate==0:
    assert abs(q-float(baseline[k]['local_margin']))<.001 and abs(w-float(baseline[k]['smooth_margin']))<.001
   out.append(dict(family=k[0],km=k[1],wind=k[2],rate=rate,local=q,smooth=w))
 e.write('stress',out)
 for change in [-3,-2,-1,0,1]:
  a=[i for i in out if i['rate']==change]
  for key in ['local','smooth']:
   prior=np.array([i[key] for i in a if i['family']=='prior'])
   light=np.array([i[key] for i in a if i['family']=='light'])
   assert [(i['wind'],i['km'])for i in a[:34]]==[(i['wind'],i['km'])for i in a[34:]]
   print(change,key,(prior>=0).sum(),(light>=0).sum(),(prior-light).min(),(prior-light).max())
   assert (prior>light).all()
if __name__=='__main__':test()
