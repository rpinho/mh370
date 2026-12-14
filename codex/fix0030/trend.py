from proximity import *
def east(v,h,cut):
 good=(v>cut)&(h>=45)&(h<=135)
 return good[...,1:]&good[...,:-1]&(abs(angles(np.diff(h,axis=-1)))<30)
def domain(p):
 return np.all((p[:,0]>70)&(p[:,0]<115)&(p[:,1]<0)&(p[:,1]>-45))
def test():
 rng=np.random.default_rng(8531)
 h=rng.uniform(50,130,(4096,1))+rng.uniform(-5,5,(4096,2));v=rng.uniform(6.01,11,(4096,2))
 assert east(v,h,6).sum()==4096 and not east(v,h+[0,90],5).any() and not east(v-[6,0],h,5).any()
 assert not east(np.array([6.,6.]),np.array([45.,75.]),5)
 assert east(np.array([6.,6.]),np.array([45.,74.99]),5)
 assert not east(np.array([5.,6.]),np.array([45.,74.99]),5)
 p=rng.uniform([80,-40],[100,-10],(4096,2))
 assert domain(p) and not domain(p[:,::-1])
 print('4096 planted, 8192 negative pairs, 4096 swapped axes')
def run():
 rng=np.random.default_rng(5353)
 z=np.load('fixes.npz');p=z['xy'];t=z['times'];assert domain(p) and np.all(np.diff(t)==1800) and len(t)==386
 ix=np.argsort(rng.random((4096,len(p)-1)),axis=1)
 for mode in ['ellipsoid','sphere','nm']:
  v,h=step(p[:-1],p[1:],mode)
  print(mode,np.round(v[-2:],5),np.round(h[-2:],5))
  for cut in [5,6]:
   b=east(v,h,cut);s=east(v[ix],h[ix],cut)
   print(cut,'prior',int(b[:-1].sum()),len(b)-1,'new',int(b[-1]),'permuted final',int(s[:,-1].sum()),'median count',np.median(s.sum(1)))
 with open('southern.csv','w')as f:
  w=csv.writer(f);w.writerow(['name','prior','current','floor_new','sphere'])
  for r in csv.DictReader(open('positions.csv')):
   name=r['name'];xy=np.array([float(r['lon']),float(r['lat'])]);q=np.broadcast_to(xy,p.shape).copy()
   d=geo.inv(*p.T,*q.T)[2]/1000;ds=step(p,q,'sphere',1)[0]*1.852
   assert (abs(d-ds)<.006*d).all()
   w.writerow([name,*np.round([d[:-1].min(),d[-1],bound(*d[-2:]),ds[-1]],5)])
 a=np.loadtxt('southern.csv',delimiter=',',skiprows=1,usecols=(1,2,3,4));print(len(a),a.min(0),'improvements',np.sum(a[:,1]<a[:,0]),np.sum(a[:,2]<a[:,0]))
if __name__=='__main__':test();run()
