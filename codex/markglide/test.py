from checks import *
def calc(p):
 v,h=step(p[:-1],p[1:],'ellipsoid')
 j=np.arange(4,len(p))
 k=j[:,None]-np.arange(1,5)
 mask=(v[k].min(1)>8)&(abs(angles(h[k]-h[k[:,0],None])).max(1)<10)
 N=v[k]*np.cos(np.deg2rad(h[k]));E=v[k]*np.sin(np.deg2rad(h[k]))
 hd=np.rad2deg(np.arctan2(E.mean(1),N.mean(1)))%360
 speed=np.hypot(N.mean(1),E.mean(1))
 guesses=[]
 for r,b in [(speed,hd),(v[j-1],h[j-1]),(speed*0,hd),(speed*.5,hd)]:
  guesses.append(np.column_stack(geo.fwd(*p[j].T,b,r*926)[:2]))
 return mask,guesses,speed,hd
def run():
 z=np.load('fixes.npz');p=z['xy'];t=z['times']
 assert len(p)==386 and dt.datetime.fromtimestamp(t[-1],dt.timezone.utc).isoformat()=='2026-12-14T00:30:00+00:00'
 m,g,v,h=calc(p);assert m[-1]
 out=[]
 for name,b in zip(['mean','recent','stop','half'],g):
  e=geo.inv(*b[:-1].T,*p[5:].T)[2]/1000
  for label,idx in [('all',np.ones(len(e),bool)),('fast',m[:-1])]:
   print(name,label,sum(idx),sum(e[idx]<=1.5),np.median(e[idx]) if idx.any() else None)
  out.append([name,*b[-1]])
 print('velocity',v[-1],h[-1])
 for r in csv.DictReader(open('../../fix0030/src/sites.csv')):
  if r['site']in ('A','C','FD0078'):
   hd,_,d=geo.inv(*p[-1],float(r['lon']),float(r['lat']))
   print(r['site'],d/1000,angles(hd-h[-1]),d/1852/6,d/1852/v[-1])
 with open('pred.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('method lon lat'.split());w.writerows(out)
if __name__=='__main__':run()
