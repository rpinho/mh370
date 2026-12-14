from compare import *
import subprocess
from scipy.stats import rankdata
im=np.frombuffer(subprocess.check_output(['../../flapfieldtrial/env/bin/python','-B','chart.py']),np.uint8).reshape(570,886,3)
ticks=[115,185,250,321,389,460,529,600,671,740]
assert np.array_equal(np.flatnonzero((im[42:51,110:799].max(2)<160).sum(0)>4)+110,ticks)
y0=506;scale=464;dates=np.array([(dt.date(2014,m,1)-dt.date(2014,1,1)).days for m in range(1,11)])
disjoint=[np.arange(22,113),np.arange(220,255)] # Jan 23 to Apr 23, Aug 9 to Sep 12, integer days from Jan 1
def strip(image,strict=0):
 red=(image[:,:,0]>195+strict)&(image[:,:,1]<80-strict)&(image[:,:,2]<80-strict);red[:125]=False;red[507:]=False
 result=[]
 for x in range(886):
  y=np.where(red[:,x])[0];result.append([np.nan]*3 if not len(y)else [(y0-f)/scale for f in (y.max(),np.median(y),y.min())])
 return np.array(result)
def trace(day,offset=0,strict=0):
 x=np.interp(day+.5,dates,ticks)+offset
 assert np.all(((x>=164)&(x<=376))|((x>=618)&(x<=700)))
 a=strip(im,strict)
 if strict:
  assert not np.isfinite(a[250]).any()
  a[250]=(a[249]+a[251])/2
 i=np.floor(x).astype(int);f=x-i
 vals=(1-f[:,None])*a[i]+f[:,None]*a[i+1]
 assert np.isfinite(vals).all()
 return vals
def corr(x,y):
 if np.ptp(y)<1e-12:return float('nan')
 return np.corrcoef(rankdata(x),rankdata(y))[0,1]
def tests():
 rng=np.random.default_rng(1651)
 for i in range(6):
  syn=np.zeros_like(im);yn=rng.integers(188,503,886)
  for dd in [-2,-1,0,1,2]:syn[yn+dd,np.arange(886),0]=255
  assert not np.isfinite(strip(np.roll(syn,1,axis=2))).any()
  assert np.allclose(strip(syn)[:,1],(506-yn)/464)
 for n in [35,91]:
  z=rng.normal(size=(3000,n));a=rng.integers(1,n,3000)
  v=z[np.arange(3000)[:,None],(a[:,None]+np.arange(n))%n]
  assert np.all(abs(np.mean(z*v,1))<np.mean(z*z,1))
  assert np.array_equal(v[np.arange(3000)[:,None],(np.arange(n)-a[:,None])%n],z)
 print('5316 synthetic columns and negative tests, 6000 date controls')
def run():
 tests()
 obs=trace(np.concatenate(disjoint));site=np.array([55.489833,-21.35667])
 hist,origin=history('G')
 days=np.concatenate(disjoint)
 v0=dt.datetime(2014,1,1,tzinfo=dt.timezone.utc).timestamp()/3600
 field=np.stack([hist[int(v0+24*d+12)] for d in days])
 # Validate overlap with archived BRAN 2.5 m full-domain extracts, incl. dry cells.
 for mo in [3,4,8,9]:
  for idx,prefix in enumerate('uv'):
   name=prefix+'2014'+str(mo).zfill(2)
   t,u,_,_=decode(name,full(name).read_bytes())
   for hour,x in zip((t*24+H).astype(int),u):
    y=x[250:291,235:276].astype('f');y[y==-32768]=np.nan;y*=.0003051851
    assert np.array_equal(hist[hour][0,:,:,idx],y,equal_nan=True)
 tab=[];scores=[];nodes=[];observed=obs[:,1]
 table=[days,obs[:,0],obs[:,1],obs[:,2]];keys=['day','low','mid','high']
 rng=np.random.default_rng(123)
 permutations=np.column_stack([rng.integers(1,len(group),8192)for group in disjoint])
 def metric(label,v):
  speed=np.linalg.norm(v,axis=1);table.append(speed);keys.append(label)
  for sub,sl in [('full',slice(None)),('jan_apr',slice(0,91)),('aug_sep',slice(91,None))]:
   x=observed[sl];y=speed[sl]
   tab.append([label,sub,len(x),np.mean(x),np.max(x),np.mean(y),np.max(y),np.mean(v[sl,0]),np.mean(v[sl,1]),np.mean(y>.20),np.mean(abs(x-y)),corr(x,y)])
  mat=[];adj=[];seven=[]
  for sl in [slice(0,91),slice(91,None)]:
   x=observed[sl];y=speed[sl]
   mat.append([corr(x,np.roll(y,k)) for k in range(len(x))])
   adj.append([corr(x[1:-1],y[1+j:len(x)-1+j]) for j in [-1,0,1]])
   seven.append(corr(*[np.convolve(z,np.ones(7)/7,'valid')for z in (x,y)]))
  total=np.average(adj,axis=0,weights=[91,35]);random=(91*np.take(mat[0],permutations[:,0])+35*np.take(mat[1],permutations[:,1]))/126
  measured=(91*mat[0][0]+35*mat[1][0])/126
  scores.append([label,measured,*total,*seven,int((random>=measured).sum())if np.isfinite(measured)else -1,8192])
 for k,depth in enumerate([2.5,7.5]):
  fieldk=field[:,k];flag,near,corner=indexed(fieldk,site,.1,*origin)
  print('depth',depth,'dry?',flag)
  metric(f'z{k}model',near);metric(f'z{k}corner',corner)
  j,i=np.where(np.isfinite(fieldk[0,:,:,0]));xy=np.stack([i,j],1)*.1+origin
  d=cc.d_geo(np.tile(site,(len(xy),1)),xy)
  for kk,ix in enumerate(np.argsort(d)[:4]):
   key=f'z{k}node{kk}';nodes.append([key,depth,flag,*xy[ix],d[ix]])
   metric(key,fieldk[:,j[ix],i[ix]])
 print('digitization extremes',obs.mean(0),'pixel shifts',[(p,np.mean(trace(days,p,28)[:,1])) for p in [-1,0,1]])
 save('trace',' '.join(keys),np.stack(table,1))
 save('station','label interval n chart_mean chart_max model_mean model_max east north above20 mae spearman',tab)
 save('phase','label weighted_rho shiftminus shift0 shiftplus week_first week_last shifts_ge n',scores)
 save('nodes','label depth dry x y km',nodes)
if __name__=='__main__':run()
