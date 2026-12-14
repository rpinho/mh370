from measure import *
def slope(x,y):
 x=x-x.mean()
 return (x@y)/(x@x)
def tests():
 rng=np.random.default_rng(6490)
 x=rng.normal(0,1,(65536,11))
 y=x.copy()
 y[:,4]-=.125*x[:,5];y[:,6]-=.125*x[:,5]
 for name,z,expected in [('iid',x,0),('coupled',y,-.125)]:
  # Averages taken from disjoint, independent cells
  c=z[:,5]-.5*(z[:,0]+z[:,-1]);f=z[:,[4,6]].mean(1)-z[:,[1,9]].mean(1)
  h=slope(c,f);g=slope(c,z[:,[4,6]].mean(1)-z[:,[0,10]].mean(1))
  print(name,'disjoint, expected, same background',h,expected/1.5,g)
  assert abs(h-expected/1.5)<.01 and g>.20
  assert abs(slope(c,rng.permutation(f)))<.01
 # Directional differences formula D1 = var − cov(1), D2 = var − cov(2)
 for name,z in [('iid',x),('coupled',y)]:
  a=np.mean((z[:,[4,6]]-z[:,5,None])**2)/2
  b=np.mean((z[:,[3,7]]-z[:,5,None])**2)/2
  print(name,'signed variogram proxy',1-a/b)
  if name=='iid':assert abs(1-a/b)<.015
  else:assert 1-a/b<-.10
def line(z):
 c=z[:,5]-.5*(z[:,0]+z[:,10]);f=z[:,[4,6]].mean(1)-z[:,[1,9]].mean(1)
 p=np.array([np.mean((z[:,[5-j,5+j]]-z[:,5,None])**2)/2 for j in [1,2,3]])
 return np.array([slope(c,f),1-p[0]/p[1],1-p[0]/p[2],p[0],p[1],p[2]])
def run():
 tests()
 meta,name,x,r,pat=retrieve();q=name=='random';d,i,j,h,mode,moon,ok,lon,lat,view=meta.T
 # Intensity and negative pair statistics computed only in background chips with distal regions typical.
 b,s,c,m,up,down,f=stats(x)
 rng=np.random.default_rng(574)
 q=nonover(q,d,i,j,rng.random(len(d)))
 z=q&(s>0)&(s<5)&(m<=12)
 print('before/after',q.sum(),z.sum())
 rows=[]
 for key,sel in [('all',q),('trim',z),('mode9',z&(mode==9)),('day66',z&(d==66)),('66mode9',z&(mode==9)&(d==66))]:
  for kind,u in [('raw',x),('centered',x-pat),('calibrated',r)]:
   v=u[sel,5]
   for trim in [0,8]:
    # winsorize around outer-ring median
    if trim:
     bias=np.median(u[sel][:,ring],axis=1,keepdims=True)
     w=np.clip(v-bias,-trim*(.03 if kind=='calibrated' else 1),trim*(.03 if kind=='calibrated' else 1))
    else:w=v
    estimate=line(w)
    days=d[sel]
    if len(np.unique(days))>2:
     vals=np.array([line(w[days!=dd]) for dd in np.unique(days)])
     mini,maxi=vals[:,1].min(),vals[:,1].max()
    else:mini,maxi=np.nan,np.nan
    rows.append(dict(key=key,kind=kind,trim=trim,n=len(v),slope=estimate[0],signedLag2=estimate[1],signedLag3=estimate[2],lag1=estimate[3],lag2=estimate[4],lag3=estimate[5],leaveDayOutMin=mini,leaveDayOutMax=maxi))
   if kind=='raw':
    for t in [0,3,5,7]:
     bias=np.median(u[sel][:,ring],axis=1)
     ok=(v[:,5]-bias>=t)
     if ok.any():
      diff=v[ok][:,[4,6]].mean(1)-bias[ok]
      print('center≥',t,key,ok.sum(),'median mean sides DN',np.median(diff),'mean≤-3.5',sum(diff<=-3.5))
 write('noise',rows)
if __name__=='__main__':run()
