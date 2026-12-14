from core import *
from scipy.optimize import minimize_scalar
def contours(y,h,t,ep,us):
 a=state(-30.584+t*delay,ep)[0];r=(us+495679)*C/2e6-norm(a-ground)
 q=vec(0,y,h);x=q[...,0];z=q[...,2]
 ang=np.arccos((x*x+norm(a[:2])**2+(z-a[-1])**2-r*r)/(2*x*norm(a[:2])))
 return np.rad2deg(ang+np.arctan2(a[1],a[0]))
def closest(x,y,us=18400):
 def f(lat):
  return g.inv(x,y,contours(lat,0,0,'hermite',us),lat)[2]
 z=minimize_scalar(f,bounds=(y-2,y+2),method='bounded')
 assert z.success and abs(z.x-y)<1.8
 return np.sign(terms(x,y,0.,0,'hermite')[0]-us)*z.fun
def read(n):return list(csv.DictReader(open(n+'.csv')))
def sites():
 out=[]
 for row in read('sites'):
  out.append(['N'+row['index'],'N',float(row['lon']),float(row['lat'])])
 for row in read('ids')[:3]:out.append([row['site'],'N',float(row['lon']),float(row['lat'])])
 allr=read('mapped')
 for row in read('joint'):
  if row['kind']not in ('blank','extra'):continue
  a=(allr[int(row['row'])] if row['kind']=='blank'else next(t for t in read('targets')if t['name']==row['row']))
  out.append(['S'+row['row'],'S',float(a['lon']),float(a['lat'])])
 out.append(['patch','P',*target])
 assert len(out)==80
 return out
def vars(ep):
 S=[state(-30.584+delay*i,ep)for i in range(2)]
 d=35e6
 assert min([norm(s)-6.4e6 for s,v in S]+[norm(ideal)-6.4e6])>d
 eps=(max(norm(s-ideal)for s,v in S)+14000)/d
 return S,d,eps
def empirical():
 out=[]
 for name,kind,x,y in sites():
  q,a,c=terms(x,y,0.,0,'hermite')
  out.append(dict(name=name,group=kind,x=x,y=y,us=q,offset=q-18400,km=closest(x,y)/1000.,level=a,vert=c[2],horiz=norm(c[:2])))
 save('points',out)
 for r in out[:28]+out[-1:]:print(r['name'],round(r['offset'],2),round(r['km'],2))
 for kind in ('N','S'):
  a=np.array([r['km']for r in out if r['group']==kind]);print(kind, np.percentile(a,[0,25,50,75,100]))
def test():
 rng=np.random.default_rng(137)
 for ep in ('hermite','linear'):
  y=rng.uniform(-40,-25,4096);h=rng.uniform(-500,13500,4096)
  q=rng.uniform(18200,18620,4096)
  for t in (0,1):
   x=contours(y,h,t,ep,q)
   b,f,c=terms(x,y,h,t,ep)
   assert np.max(abs(q-b))<1e-6 and (abs(q-b[::-1])<.1).sum()<10
   assert min(c[:,2])>3.35 and max(c[:,2])<3.56
   print(ep,t,'4096 arc inversions incl swapped negatives',c[:,2].min(),c[:,2].max())
if __name__=='__main__':test();empirical()
