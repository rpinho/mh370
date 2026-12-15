"""Exploratory checks after observing the failed held-out classification. No refit."""
from evaluate import *
def compare():
 model=json.loads(Path('original.json').read_text())
 d=get(False);V=apply(d,model);th=model['threshold']
 over=V>th;good=d['good'];kms=d['km'][:,0]
 # April map transformation from earlier frame-tick calibration
 X,Y=utm.transform(95.3,-33.177)
 x,y,npx=np.load(data/'purple.npy').T
 xy=np.c_[X+91.6258*(x-976.614),Y+91.6465*(440.88-y)]-origin
 p=xy@u;t=xy@v
 rows=[];profiles=[];quals=[];eq=[]
 with np.load(data/'samples.npz') as ds:
  for end,mask in [('NE',kms<=24),('SW',kms>=80)]:
   eligible=mask&good[:,target]&((good&candidate).sum(1)>0)
   assert mask.sum()==17
   fraction=np.zeros_like(V)
   for i in np.flatnonzero(eligible):
    count=np.r_[0,np.cumsum((ds[str(kms[i])]<=0).sum(0))]
    fraction[i]=1-(count[192::10]-count[:-192:10])/(80*192)
   full=fraction==1
   for j in np.flatnonzero(candidate|(offsets==0)):
    a=eligible&good[:,j];off=offsets[j]
    if not a.any():continue
    # Plot mask is a diagnostic only. Require a 500 m margin within the figure's color extraction area.
    pts=origin+u*kms[a,None]*1000+v*off
    gx=(pts[:,0]-X)/91.6258+976.614;gy=440.88-(pts[:,1]-Y)/91.6465
    inside=(gx>101)&(gx<1354)&(gy>20)&(gy<899)&~((gy>509)&(gx>994))
    nearby=np.hypot(p-kms[a,None]*1000,t-off)<500
    purple=((nearby&(npx>=5)).any(1)&inside).sum()
    delta=V[a,j]-V[a,target]
    rows.append(dict(end=end,offset=off,selected=int(a.sum()),inframe=int(inside.sum()),purple500=int(purple),fractionMedian=md(fraction[a,j]),allPositive=full[a,j].sum(),allPositiveAlerts=(full[a,j]&over[a,j]).sum(),higher=int((delta>0).sum()),alerts=int(over[a,j].sum()),targetAlerts=int(over[a,target].sum()),diffMedian=md(delta),brightness=md(d['brightness'][a,j]),terrain=md(d['slope'][a,j]),tileEdge=ratio(d['cross'][a,j])))
    if off not in [0,-6600,7800]:continue
    use=abs(Z-off)<480
    slices=[]
    for k in kms[a]:
     z=ds[str(k)][:,use].astype(float)
     z[z<=0]=np.nan
     slices.append(np.ma.masked_invalid(z).mean(0).filled(np.nan))
    stack=np.stack(slices)
    for dist,b in zip(Z[use]-off,stack.T):
     b=b[np.isfinite(b)]
     profiles.append(dict(end=end,offset=off,across=dist,n=np.isfinite(b).sum(),mean=ratio(b),median=md(b)))
   # Any label contamination is unknown. Show sensitivity to removing locations near visible marks.
   near=np.zeros_like(good)
   for i in np.flatnonzero(eligible):
    patches=np.abs(p-kms[i]*1000)<500
    near[i]=np.any((np.hypot(p[patches,None]-kms[i]*1000,t[patches,None]-offsets)<500)&(npx[patches,None]>=5),axis=0)
   controls=eligible[:,None]&good&candidate
   for kind,m in [('all',controls),('distant',controls&~near),('full99',controls&(fraction>=.99)&(fraction[:,target,None]>=.99)),('full999',controls&(fraction>=.999)&(fraction[:,target,None]>=.999)),('full960',controls&full&full[:,target,None]),('no_edge',controls&~d['cross']&~d['cross'][:,target,None]),('level',controls&(d['slope']<=3)&(d['slope'][:,target,None]<=3)),('nonzero',controls&(d['frac']==1)&(d['frac'][:,target,None]==1))]:
    hit=(m&over)
    quals.append(dict(end=end,subset=kind,n=m.sum(),alerts=hit.sum(),fraction=ratio(over[m]),stations=m.any(1).sum(),withAlert=hit.any(1).sum(),onLine=over[m.any(1),target].sum(),targetWins=ratio((V[:,target,None]>V)[m])))
   tests=over[eligible]&controls[eligible]
   for step in [1,2,4,8,12]:
    # Enumerate all systematic starting phases when thinning the fixed set of 76 controls.
    for phase in range(step):
     jj=np.flatnonzero(candidate)[phase::step]
     eligible0=controls[eligible][:,jj].any(1)
     eq.append(dict(end=end,step=step,phase=phase,eligible=eligible0.sum(),alerts=tests[:,jj].any(1).sum()))
 write('lines',rows);write('profiles',profiles);write('secondary',quals);write('thinning',eq)
 for end in ['NE','SW']:
  l=[r for r in rows if r['end']==end and r['selected']>=10 and r['offset']!=0]
  print(end,len(l),'parallel controls, higher score at majority of shared stations:',[r['offset'] for r in l if 2*r['higher']>r['selected']])
  print([r for r in rows if r['end']==end and r['offset'] in [0,-6600,7800]])
if __name__=='__main__':compare()
