import numpy as np,json,csv,zlib,hashlib,datetime as dt,itertools
from scipy.ndimage import label
from pathlib import Path
from pyproj import Geod,Proj
G=Geod(ellps='WGS84')
assert __debug__
meta=json.loads(Path('gp.json').read_text())
a,_,x,_,e,y=meta['trans']
blob=Path('gp.blocks').read_bytes()
summ=json.loads(Path('summary.txt').read_text().split('\n',2)[2])
def patch(k):
 r,c,u,h=meta['windows'][k]
 def read(i,j):
  pos,n,d,_=meta['blocks'][f'{i},{j}']
  s=blob[pos:pos+n];assert hashlib.sha256(s).hexdigest()==d
  return np.frombuffer(zlib.decompress(s),meta['dtype']).reshape(512,512)
 cut=np.block([[read(i,j) for j in range((c-u)//512,(c+u)//512+1)]for i in range((r-u)//512,(r+u)//512+1)])
 v,w=(r-u)%512,(c-u)%512
 img=cut[v:v+2*u+1,w:w+2*u+1]
 assert hashlib.sha256(img.tobytes()).hexdigest()==h
 conn,n=label(img==0);sizes=np.bincount(conn.ravel());sizes[0]=0
 i,j=np.where(sizes[conn]>=300);q=np.argmin((i-u)**2+(j-u)**2)
 i,j=np.where(conn==conn[i[q],j[q]])
 assert min(i.min(),j.min(),2*u-i.max(),2*u-j.max())>0 and len(i)==summ[k]['native']
 xx,yy=x+a*(c-u+j+.5),y+e*(r-u+i+.5)
 center=summ[k]['centroid_deg']
 assert np.allclose([xx.mean(),yy.mean()],center,rtol=0,atol=5.1e-8)
 pr=Proj(proj='aeqd',lat_0=center[1],lon_0=center[0],ellps='WGS84')
 xy=np.array([np.column_stack(pr(xx+a*dx,yy+e*dy))for dx,dy in [(0,0),(-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)]])
 u=np.linalg.eigh(np.cov(xy[0].T))[1][:,-1];u*=np.sign(u[0])
 v=np.array([-u[1],u[0]])
 return center,pr,xy.reshape(-1,2),np.array([u,v])
def layout(obj,outer,pad,views):
 center,pr,xy,frame=obj
 for view in range(views):
  u,v=frame if not view else np.array([frame[1],-frame[0]])
  p=xy@u;q=xy@v
  lo,hi=p.min()-pad-250,p.max()+pad+250
  start,end=q.min()-pad,q.max()+pad
  width=outer-40;mid=(start+end)/2
  n=max(1,int(np.ceil((end-start-width)/(.8*width)))+1)
  for j in range(n):
   offset=mid+(j-(n-1)/2)*width*.8-(outer+40)/2
   A,B=[pr(*(u*t+v*offset),inverse=True)for t in [lo,hi]]
   cost=sum(G.inv(*b,*d)[2]for b,d in [(center,A),(A,B),(B,center)])
   yield [view,j,*A,*B,cost]
def ship():
 s=Path('phase3.js').read_text();rows=next(iter(json.loads(s[s.index('{'):s.rindex('}')+1])['data'].values()))
 return {dt.datetime.strptime(d,'%Y-%m-%d %H:%MZ'):(lo,la)for d,la,lo,*_ in rows}
def run():
 sites=[patch(i)for i in range(10)]
 paths=[sites[j][0]for j in [9,8,7,6,5,4,0,1,2,3]]
 assert sum(len(s[2]) for s in sites)==5*30378
 tracks=ship()
 routes={}
 for key,h1,h2 in [('primary',19,12),('slower',22,15),('earlier',16,8),('both_slow',19,8)]:
  t1,t2=dt.datetime(2026,1,20,h1),dt.datetime(2026,1,23,h2)
  p=[tracks[t1],*paths,tracks[t2]]
  total=sum(G.inv(*a,*b)[2]for a,b in zip(p,p[1:]))/1852
  cap=(t2-t1).total_seconds()/3600
  assert cap<=65
  if key=='primary':assert abs(total-129.5856)<.0001
  prev=[G.inv(*tracks[t-dt.timedelta(hours=1)],*tracks[t])[2]/1852 for t in (t1,t2)]
  assert max(prev)*1.5<=15
  print(key,'prior knots',*np.round(prev,4),'hours',cap,'transit nm',round(total,4),'available h',round(cap-3-total/3.665,3))
  routes[key]=cap-3-total/3.665
 with open('lines.csv','w') as lf,open('budgets.csv','w')as bf:
  L=csv.writer(lf,lineterminator='\n');B=csv.writer(bf,lineterminator='\n')
  L.writerow('outer_m buffer_m site view line start_lon start_lat end_lon end_lat roundtrip_m'.split())
  B.writerow('outer_m buffer_m looks lines loops_km turn_min work_h primary_h slower_h earlier_h both_slow_h primary_break_even_turn_min'.split())
  for outer,pad in itertools.product([100,160,240],[0,50,100,200]):
   lines=[[k,*r]for k,s in enumerate(sites)for r in layout(s,outer,pad,2)]
   for r in lines:L.writerow([outer,pad,*r])
   for views in (1,2):
    lengths=[r[-1]for r in lines if r[1]<views];n=len(lengths)
    moving=sum(lengths)/1852/3
    for turn in [0,5,10,15]:
     cost=moving+turn*n/60
     B.writerow([outer,pad,views,n,round(sum(lengths)/1000,5),turn,round(cost,5),*[round(z-cost,5)for z in routes.values()],round((routes['primary']-moving)*60/n,5)])
if __name__=='__main__':run()
