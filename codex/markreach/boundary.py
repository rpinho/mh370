from route import *
points=np.array([[float(r['longitude']),float(r['latitude'])]for r in csv.DictReader(open('centroids.csv'))])
T,_=dp(distance(points,points,G))
for k,data in datasets():
 if k not in ['March-before','phase2','phase3','tracking']:continue
 tag='phase2' if k=='March-before' else k
 allrows=load(tag);i=allrows.index(data[0])
 if not i:continue
 prev=allrows[i-1]
 step=(data[0][0]-prev[0]).total_seconds()/3600
 assert step==(.5 if k=='tracking' else 1)
 pos=np.array([r[1:]for r in [prev]+data])
 vel=G.inv(*pos[:-1].T,*pos[1:].T)[2]/(1852*step)
 t=np.arange(len(data))*step
 D=distance(pos[1:],points,G)
 required=3+((D[0,:,None]+T).min(axis=0)+D).min(axis=1)/3.665
 for cap in [3,5,20]:
  m=(t>3)&(t<=65)&(vel<=cap)&(vel[0]<=cap)
  if not m.any():continue
  print(k,cap,'incoming',round(vel[0],5),'extra pairs',sum(m),'best h per stop',round(max(t[m]-required[m])/10,6),'extra feasible at 3h',sum(m&(t-required>=30)))
