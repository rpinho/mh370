from refine import *
from scipy.ndimage import gaussian_filter1d
from concurrent.futures import ThreadPoolExecutor
def paired(t,s):
 t=t-t.mean(axis=1)[:,None];s=s-s.mean(axis=1)[:,None]
 return np.sum(t*s,axis=1)/(np.linalg.norm(t,axis=1)*np.linalg.norm(s,axis=1))
def one(seed):
 rng=np.random.default_rng(seed)
 a=image(266)
 audit(a)
 c=columns(a);strict=columns(a,True)
 assert np.isfinite(c[250,0]) and not np.isfinite(strict[250,0])
 center=np.arange(23,111)+.5
 # Use actual plotted scale and duration, raster guide as synthetic data, curves with modest temporal smoothing.
 curves=rng.normal(size=(1000,len(center)))
 curves=gaussian_filter1d(curves,1.5,axis=1)
 curves=np.clip(.07+.035*curves/curves.std(),.008,.2)
 # Synthetic lines rendered in faster 215-column cut. Implemented alternate red mask + primary cross-check.
 subx=where(center);x0=int(subx.min())-4;w=int(subx.max())-x0+6
 out=[]
 for i,curve in enumerate(curves):
  p=Image.new('L',(w,120),0)
  pen=ImageDraw.Draw(p);y=np.rint(110-464*curve).astype(int)
  width=4+i%2
  pen.line(list(zip((np.rint(subx).astype(int)-x0).tolist(),y.tolist())),255,width=width,joint='curve')
  pix=np.array(p)>0
  a1=pix.argmax(0);a2=len(pix)-1-pix[::-1].argmax(0)
  valid=pix.any(0)
  z=np.interp(subx-x0,np.nonzero(valid)[0],(110-(a1[valid]+a2[valid])/2)/464)
  out.append(z)
  if i<4:
   primary=sample(columns(render(center,curve,width)),center,allow_missing=True)
   use=np.isfinite(primary[:,0])
   assert use.sum()>=86 and np.corrcoef(primary[use,0],z[use])[0,1]>.97
 out=np.array(out)
 # Circular shifts would allow consecutive days to masquerade as controls, retain 20+ days separation.
 shifts=rng.integers(20,len(center)-20,size=len(curves))
 shifted=np.take_along_axis(out,(np.arange(len(center))[None,:]+shifts[:,None])%len(center),axis=1)
 true=paired(curves,out);neg=paired(curves,shifted);flip=paired(curves,-out)
 assert (true>.8).all() and (flip>.8).sum()==0
 return np.column_stack([true,neg,flip])
def stress():
 with ThreadPoolExecutor(3)as e:
  controls=np.concatenate(list(e.map(one,[57,771,8212])))
 print('synthetic clean recoveries, lagged false positives, inverse false positives at r>.8',len(controls),np.sum(controls>.8,axis=0))
 print('min median max',np.round(np.percentile(controls,[0,50,100],axis=0),5))
 # Alternative block randomization, preserve within-window short-term autocorrelation.
 t,sites=grid();m=np.linalg.norm(sites[0][-1][:,1],axis=1)
 c=columns(image(266));rng=np.random.default_rng(9705)
 for length in [4,7,14]:
  rot=[];obs=[]
  for l,h in windows:
   idx=(t>l+2)&(t<h-1)
   v=sample(c,t[idx])[:,0]
   vals=m[idx]
   blocks=[vals[i:i+length] for i in range(0,len(vals),length)]
   nulls=np.stack([np.concatenate([blocks[i]for i in rng.permutation(len(blocks))])for _ in range(3000)])
   rot.append(paired(nulls,np.broadcast_to(v,nulls.shape)))
   obs.append(np.corrcoef(v,vals)[0,1])
  print('block permutation',length,'of 3000',np.sum(np.mean(rot,axis=0)>=np.mean(obs)-1e-12))
 # Verify exact dates, omitted dead region, cross implementation model magnitude and target windows.
 rows=list(csv.DictReader(open('series.csv')))
 assert len(rows)==129 and rows[0]['date']=='2014-01-22' and rows[-1]['date']=='2014-09-13'
 for row in rows:
  assert abs(np.hypot(float(row['east']),float(row['north']))-float(row['model']))<2e-7
  assert not ('2014-04-25'<=row['date']<'2014-08-09')
 assert all((jan+timedelta(days=d)).hour==12 for d in t)
 assert (jan+timedelta(days=t[0])).date().isoformat()=='2014-01-01'
 # Verify trace above signal gap is not counted. It is a single connecting segment.
 assert np.nanmax(c[390:600,6])<=6
 assert np.nanmin(c[390:600,6])>=3
 print('controls complete')
if __name__=='__main__':stress()
