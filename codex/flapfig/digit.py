import pymupdf as fitz
from pathlib import Path
import numpy as np,csv
from concurrent.futures import ThreadPoolExecutor
import subprocess,sys
pdf='../../flapwest/raw/part1e.pdf'
report=[]
def log(*x):
 report.append(' '.join(map(str,x)))
 print(report[-1],flush=True)
# Explicitly condition the interval on a linear, monotonically increasing scale.
# Ticks at 0..40. ±1.5 px for endpoint span, each extreme tick ±1 px.
Slo=40*(181-1.5)/(149+2)
Shi=40*(181+1.5)/(149-2)
def bounds(k):
 # Union of plausible edge-based assignment and nearest uniform center assignment
 # with unsaturated values at inferred scale, and expanded top interval for saturation
 mid=48.5*(k+.5)/64
 lo=Slo*np.clip(np.minimum(k/64,(k-.5)/63),0,1)
 hi=Shi*np.clip(np.maximum((k+1)/64,(k+.5)/63),0,1)
 hi=np.where(k==63,100.,hi)
 return np.stack((lo,mid,hi))
def runs(a):
 return a[np.r_[True,a[1:]!=a[:-1]]]
def classify(value,v):
 return np.floor(np.clip(value/v,0,1)*64).astype(int).clip(0,63)
def decode(pixels,bar):
 # Indexed color table. Pixel values are arbitrarily permuted identifiers.
 ranks=np.full(256,-1)
 ranks[bar]=np.arange(64)
 ans=ranks[pixels]
 if np.any(ans<0):raise ValueError('unknown colour')
 return ans
def controls():
 rng=np.random.default_rng(774)
 n=100000
 b=rng.uniform(0,100,n)
 v=rng.uniform(Slo,Shi,n)
 k=np.where(np.arange(n)%2,np.rint(np.clip(b/v,0,1)*63).astype(int),classify(b,v))
 lookup=rng.permutation(np.arange(2,66)).astype(np.uint8)
 answer=decode(lookup[k],lookup)
 assert np.array_equal(answer,k)
 lo,mid,hi=bounds(answer)
 assert np.all((lo<=b)&(b<=hi))
 assert (hi[answer==63]==100).all() and (lo[answer==0]==0).all()
 try:decode(np.array([0,1]),lookup)
 except ValueError:pass
 else:raise AssertionError
 # A scrambled color dictionary must fail at injection reconstruction.
 bad=decode(lookup[k],np.roll(lookup,28))
 assert not np.any(k==bad)
 wrong=((bad+1)%64==k).sum()
 assert wrong==0
 control=(k<63)
 badagree=(bad[control]==rng.permutation(k[control])).mean()
 assert badagree<.03
 log(n,'blind color injections covered, shuffled agreement',round(float(badagree),5))
def direct():
 doc=fitz.open(pdf)
 assert doc[23].get_image_info(xrefs=True)[1]['xref']==92
 a=np.frombuffer(doc.xref_stream(92),np.uint8).reshape(450,900)
 assert np.all(a[39,612:879]==66) and np.all(a[356,612:879]==66)
 assert np.all(a[40:356,878]==66)
 xt=np.flatnonzero(a[37,612:879]==66)+612
 yt=np.flatnonzero(a[:,51]==66)
 assert len(xt)==22 and len(yt)==16
 assert max(abs(yt-(39+317*np.arange(1,17)/16)))<=1
 ticks=np.flatnonzero(a[416,630:830]==66)+630
 assert np.array_equal(ticks,[642,679,716,754,791])
 bar=runs(a[412,642:823])
 assert len(np.unique(bar))==len(bar)==64
 panel=a[40:356,612:878]
 by=np.r_[40,41+np.flatnonzero(np.any(panel[1:]!=panel[:-1],axis=1)),356]
 bx=np.r_[612,613+np.flatnonzero(np.any(panel[:,1:]!=panel[:,:-1],axis=0)),878]
 assert len(by)==49 and max(abs(by[:-1]-np.linspace(40,357,49)[:-1]))<=.51 and by[-1]==356
 assert np.all(np.min(abs(bx[:-1,None]-np.linspace(612,879,23)[None,:]),axis=1)<=1)
 # Two missing internal x boundaries from identical terminal columns.
 yy=(by[1:]+by[:-1]-1)//2
 cells=decode(a[np.ix_(yy,xt)],bar)
 assert np.array_equal(cells[:,19],cells[:,20]) and np.array_equal(cells[:,20],cells[:,21])
 # Regression for inconsistent tick alignment on the May 2016 side.
 bad=decode(a[np.ix_(yy,xt-4)],bar)!=cells
 assert np.where(bad)[0].size==7 and np.unique(np.where(bad)[1]).tolist()==[19]
 for dx in range(-3,4):
  for dy in range(-2,3):
   assert np.array_equal(cells,decode(a[np.ix_(yy+dy,xt+dx)],bar))
 return cells
def independent():
 # Full page RGB rendering in separate process, independent from indexed stream code.
 cmd=[sys.executable,'render.py']
 return np.frombuffer(subprocess.check_output(cmd),dtype=np.uint8).reshape(48,22)
def dates():
 return np.arange(np.datetime64('2014-08'),np.datetime64('2016-06')).astype(str)
def outname(header,name):
 f=open(name,'w')
 data=csv.writer(f,lineterminator='\n');data.writerow(header)
 return f,data
def summary(cells):
 lo,mid,hi=bounds(cells)
 log('legend endpoint sensitivity percent',round(Slo,3),round(Shi,3),'max non-saturated interval width',round(float((hi-lo)[cells<63].max()),3))
 log('right-censored cells (zero-based)',np.argwhere(cells==63).tolist())
 log('floor-color counts',int((cells==0).sum()),'of',cells.size)
 month=dates()
 ids=['north_degS','south_degS','mid_degS']
 def pos(i):
  return [f'{26+(i+x)/3:.6f}'for x in (0,1,.5)]
 f,d=outname(ids+['month','color_rank','lo_pct','center_pct','hi_pct','top_censored'],'monthly.csv')
 for i,j in np.ndindex(cells.shape):d.writerow(pos(i)+[month[j],cells[i,j],*[f'{a[i,j]:.3f}' for a in (lo,mid,hi)],int(cells[i,j]==63)])
 f.close()
 late=np.array([6.,31,30,31,3])/101
 est=bounds(cells[:,1:6])@late
 flat=bounds(cells[:,2:5]).mean(axis=2)
 early=bounds(cells[:,:5])@late
 delayed=bounds(cells[:,2:7])@late
 def array(xs):return [f'{n:.3f}'for n in xs]
 f,d=outname(ids+['weighted_lo_pct','weighted_center_pct','weighted_hi_pct','ond_lo_pct','ond_center_pct','ond_hi_pct','one_row_shift_lo_pct','one_row_shift_hi_pct','advance_month_center_pct','delay_month_center_pct'],'late.csv')
 for i in range(48):
  neighbor=est[:,max(0,i-1):min(48,i+2)]
  d.writerow(pos(i)+array(est[:,i])+array(flat[:,i])+array([neighbor[0].min(),neighbor[2].max(),early[1,i],delayed[1,i]]))
 f.close()
 # Assess published qualitative trough near 35–36 S, not a blind search.
 def region(la,lb):
  return np.s_[(la-26)*3:(lb-26)*3]
 ranges=[(33,35),(35,36),(36,37),(37,39),(39,42)]
 for a,b in ranges:
  s=region(a,b)
  log('equal-bin means',a,b,'weighted',*array(est[:,s].mean(axis=1)),'OND',*array(flat[:,s].mean(axis=1)))
 # Compare a single-cell perturbation of source-band labels and the time index.
 for shift in (-1,0,1):
  for m,p in enumerate([early,est,delayed]):
   def agg(a,b):
    return p[:,(a-26)*3+shift:(b-26)*3+shift].mean(axis=1)
   L,U,R=agg(33,35),agg(35,36),agg(36,37)
   log('row/month shift',shift,m-1,'lower contrast in pp',*array([L[0]-U[2],R[0]-U[2]]))
 # Gross scrambling of labels is tested as a decoder control only.
 rng=np.random.default_rng(501)
 n=5000
 matched=np.zeros(n)
 for i in range(n):
  bad=cells[rng.permutation(48),:][:,rng.permutation(22)]
  matched[i]=np.mean(bad==cells)
 assert matched.max()<.7
 log('5000 row-column shuffles maximum match fraction',round(matched.max(),5))
if __name__=='__main__':
 controls()
 with ThreadPoolExecutor(2)as pool:
  rgb=pool.submit(independent);indexed=pool.submit(direct)
  cells=indexed.result();alt=rgb.result()
 assert np.array_equal(cells,alt)
 log(cells.size,'indexed, shifted and rendered color ranks agree')
 summary(cells)
 Path('audit.txt').write_text('\n'.join(report)+'\n')
