import radio
from radio import *
def near(x,y,ep):
 k,m,T,V,Q=cells(ep)
 refs=np.array([np.nan]+[float(r['reference_s'])for r in read('clock')])
 retain=(T[:,0]<=refs[k]+60)&(T[:,2]>=refs[k]-60)
 assert set(k[retain])=={4,10}
 sub=subset(cells(ep),retain)
 widths=[]
 for step in [10,5,2,1,.5,.25]:
  if not len(sub[0]):break
  ok=[]
  for j in range(0,len(sub[0]),24):
   L,U,F,G=score((x,y),ep,subset(sub,slice(j,j+24)),2120,0,step,0,1,True)
   zd=np.maximum(margins(L),-margins(U)).max((-1,-2))
   ok.append((np.maximum(zd-1,freq(F,G))<=1.e-7).any(1))
  sel=np.concatenate(ok)
  sub=subset(sub,sel)
  widths.append(str(len(sub[0])))
  if step==.25 or len(sub[0])>2048:break
  sub=split(sub)
 return '/'.join(widths),set(sub[0])
def pts(p):
 return [(int(t['component']),float(t['test_lon']),float(t['test_lat']))for t in read(p)if t['has_disk']=='yes']
def match(x,y,r):
 if not r:return (-1,np.inf)
 n,X,Y=map(np.asarray,zip(*r));d=g.inv(*np.broadcast_arrays(x,y,X,Y))[2]
 return int(n[d.argmin()]),float(d.min())
if __name__=='__main__':
 raw=pts('primary_enclosed_refined')
 alt=pts('dhj0valid_enclosed_refined')
 old=pts('gp')
 radio.rows=lambda:raw
 radio.maps()
 out=[]
 for (n,x,y),u in zip(raw,read('distances'),strict=True):
  assert int(u['id'])==n
  a,b=match(x,y,alt);c,d=match(x,y,old)
  m1,h=near(x,y,'hermite');m2,l=near(x,y,'linear')
  out.append(dict(id=n,lon=x,lat=y,alt=a,delta_m=b,gp=c,gp_m=d,**{k:v for k,v in u.items()if k!='id'},hermite=m1,linear=m2,either=bool(h|l),both=bool(h&l)))
  print(n,a,round(b,2),round(d,1),m1,m2,flush=True)
 save('screen',out)
