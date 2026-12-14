from proximity import *
def distances(p,a,b,g):
 aa=np.repeat([a],len(p),axis=0);bb=np.repeat([b],len(p),axis=0)
 return g.inv(*p.T,*aa.T)[2]/1852,g.inv(*p.T,*bb.T)[2]/1852,g.inv(*a,*b)[2]/1852
def scalar(a,b,u,v,g):
 return sum(g.inv(*x,*y)[2] for x,y in [(u,a),(a,b),(b,v)])/1852
def trial():
 rng=np.random.default_rng(1730)
 a,b=rng.uniform([87,-40],[95,-30],(2,2))
 p=rng.uniform([87,-40],[95,-30],(4096,2))
 q=rng.permutation(4096);A,B,ab=distances(p,a,b,geo)
 vals=np.array([scalar(a,b,u,v,geo)for u,v in zip(p,p[q])])
 assert np.max(abs(vals-(A+ab+B[q])))<1e-8
 assert (abs(vals-(A+ab+B))<.001).sum()<12
 assert np.all(A+B>=ab-1e-8)
 print('4096 injected routes maximum nm error',np.max(abs(vals-(A+ab+B[q]))))
def run():
 data=np.load('fixes.npz');t,p=data['times'],data['xy']
 c=coords();a,b=c['A'],c['12062']
 def stamp(i):return dt.datetime.fromtimestamp(t[i],dt.timezone.utc).strftime('%d %H:%M')
 out=[]
 for m,g in [('WGS84',geo),('sphere',Geod(a=6371008.8,f=0))]:
  speeds=np.r_[np.inf,g.inv(*p[:-1].T,*p[1:].T)[2]/926]
  A,B,ab=distances(p,a,b,g)
  for life in [60,65,76]:
   for cap in [999,3]:
    for j in range(len(p)-15,len(p)):
     duration=(t[j]-t)/3600;ok=(duration<=life)&(duration>15)&(speeds<=cap)&(speeds[j]<=cap)
     if ok.any():
      i=np.where(ok)[0];d=np.stack([A[i]+ab+B[j],B[i]+ab+A[j]])
      order,k=np.unravel_index(np.argmin(d/(duration[i]-15)),d.shape);src=i[k]
      dist=d[order,k];v=dist/(duration[src]-15)
      assert abs(scalar(*( (a,b) if order==0 else (b,a)),p[src],p[j],g)-dist)<1e-8
      if life==65 and cap>3 and stamp(j)=='13 14:30'and m=='WGS84':assert abs(v-3.75203778)<1e-7
      fields=[stamp(src),round(float(speeds[src]),4),['A','12062'][order],duration[src],round(float(dist),4),round(float(v),6),round(float(duration[src]-15-dist/3.665),4)]
     else:fields=['']*7
     out.append([m,life,'any'if cap>3 else cap,stamp(j),round(float(speeds[j]),4),*fields])
 with open('timing.csv','w')as f:
  w=csv.writer(f);w.writerow('model life cap pickup ship_pickup_kt launch ship_launch_kt first hours distance_nm required_kt margin_h_at_3.665'.split());w.writerows(out)
 for r in out:
  if r[0]=='WGS84'and r[1]==65:print(r)
if __name__=='__main__':trial();run()
