from pre import *
centre=(87.82659136,-37.94004827)
cases={'patch':centre}
cases.update({r['index']:(float(r['lon']),float(r['lat']))for r in m.read('sites.csv')if r['index']in ['5243','7166','12062']})
def frame(x,y,ep):
 s,_=sat(ep)
 origin=m.xyz(x,y,0)
 ray=s-origin;length=norm(ray)
 vertical=np.array([np.cos(x*m.D)*np.cos(y*m.D),np.sin(x*m.D)*np.cos(y*m.D),np.sin(y*m.D)])
 k=ray@vertical/length;assert np.min(k)>.5
 hor=np.sqrt(1-k*k)
 return length+norm(s-peri),k,hor
def upper(distance,h,geo):
 # radial normal variation along a geodesic bounded by 1/R, R=6300km.
 # ∫ tangent projection bounded by hor*D+D²/2R. Extra h*D/R covers normal tilt.
 sea,k,hor=geo;R=6300000
 assert np.all((distance>=0)&(distance<160000)) and np.all((h>=0)&(h<13000))
 lin=distance*hor+distance**2/(2*R)-(k-distance/R)*h
 return (sea+lin+(distance+13000)**2/(2*35000000.)+1)*2e6/C-495679
def scale(b):
 vals=[]
 for mean,sig in [([18400,18380],[63,43]),([18422,18387],[94,30])]:
  z=(mean-b)/sig
  vals.append(np.maximum(np.max(z,axis=-1),(z[...,0]*sig[1]+z[...,1]*sig[0])/np.hypot(*sig)))
 return np.maximum(*vals)
def check():
 r=m.read('rectangle.csv')
 x,y=np.array([[float(q[k])for q in r]for k in ['lon','lat']])
 assert np.max(m.geod.inv(np.full_like(x,centre[0]),np.full_like(y,centre[1]),x,y)[2])<790
 rng=np.random.default_rng(901)
 for ep in ['spline','linear']:
  geo=frame(*centre,ep)
  d=rng.uniform(0,90000,4096);h=rng.uniform(0,12999,len(d))
  lon,lat,_=m.geod.fwd(np.full_like(d,centre[0]),np.full_like(d,centre[1]),rng.uniform(0,360,len(d)),d)
  a=m.xyz(lon,lat,h);s,_=sat(ep)
  b=(norm(s-a[:,None,:])+norm(s-peri))*2e6/C-495679
  high=upper(d[:,None],h[:,None],geo)
  assert np.all(b<high)
  scrambled=high[rng.permutation(len(d))]
  assert (b>scrambled).any(-1).sum()>350
  z=np.array([m.tm(i,j)for i,j in b]);assert np.all(scale(high)<=z+1e-6)
  print(ep,'4096 bounds max excess, scrambled failures',round((b-high).max(),3),(b>scrambled).any(-1).sum())
def screen():
 out=[];allrows=[]
 for ep in ['spline','linear']:
  for i,p in dataset():
   f=sum((data(i,p,w,ep)for w in [1,2,4]),[])
   if not f:continue
   allrows+=f
   v=np.array([r[3:]for r in f])
   D=v[:,[2,4]]*1.01+12+800
   for site,pair in cases.items():
    geo=frame(*pair,ep)
    for off in [1,501]:
     h=np.maximum(0,v[:,[3,5]]-off)
     def req(t):return scale(upper(D+t,h,geo))
     item=dict(case=i,ep=ep,site=site,datum=off,cells=len(f))
     for t in [0,2,5,10,20]:
      z=req(1000*t)
      item['scale'+str(t)]=round(z.min(),6)
     for n in [1,2]:
      l,r=0.,50000.
      assert req(r).min()<n
      for j in range(22):
       mid=(l+r)/2
       if req(mid).min()>n:l=mid
       else:r=mid
      item['tail'+str(n)]=int(l)
     out.append(item)
     if site=='patch':print(*item.values())
 save('bounds_patch',out)
 with open('eligible.csv','w')as f:
  a=csv.writer(f,lineterminator='\n');a.writerow('case w ep a b d1 h1 d2 h2'.split());a.writerows(allrows)
if __name__=='__main__':check();screen()
