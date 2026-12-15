"""Use the frozen threshold and negative controls. Test intensities never enter the fit."""
from fit import *
def ratio(a):
 return round(float(np.mean(a)),4) if len(a)>0 else ''
def md(a):
 return round(float(np.median(a)),4) if len(a)>0 else ''
def percentile(x,controls):return float((np.sum(x>controls)+.5*np.sum(x==controls))/len(controls))
def evaluate(train=False):
 model=json.loads(Path('original.json').read_text())
 ds=get(train);V=apply(ds,model);th=model['threshold'];ok=ds['good'];over=V>th
 if not train:assert not set(ds['blocks']).intersection(model['train_blocks'])
 nuisance=np.isin(offsets,model['nuisance_offsets'])
 rows=[];pairrows=[];offsetrows=[];groups=[];blockrows=[]
 for end,lo,hi in ([('train',32,72)] if train else [('NE',8,24),('SW',80,96)]):
  inds=np.flatnonzero((ds['km'][:,0]>=lo)&(ds['km'][:,0]<=hi))
  use=[i for i in inds if ok[i,target] and np.any(candidate&ok[i])]
  ctr=ok[use]&candidate
  def select(x):return over[use][ok[use]&x]
  details=[]
  for i in inds:
   m=ok[i]&candidate
   values=V[i,m]
   eligible=i in use
   st=dict(end=end,km=ds['km'][i,0],eligible=int(eligible),n=m.sum(),coverage=round(ds['frac'][i,target],4),slope=round(ds['slope'][i,target],2),depth=round(ds['depth'][i,target],1),tile=ds['tile'][i,target],tileEdge=int(ds['cross'][i,target]),target=round(V[i,target],4) if eligible else '',hit=int(over[i,target]) if eligible else '',percentile=round(percentile(V[i,target],values),4) if eligible else '',neg_flags=over[i,m].sum() if eligible else '')
   rows.append(st)
   if not eligible:continue
   details.append(st)
   match=(m&(abs(ds['depth'][i]-ds['depth'][i,target])<=200)&(abs(ds['slope'][i]-ds['slope'][i,target])<=3)&(ds['cross'][i]==ds['cross'][i,target]))
   for kind,mask in [('same_tile',match&(ds['tile'][i]==ds['tile'][i,target])),('any_tile',match),('nominal',m&nominal),('brightness',ok[i]&nuisance),('same_edge',m&(ds['cross'][i]==ds['cross'][i,target])),('all',m)]:
    if mask.any():pairrows.append(dict(end=end,km=ds['km'][i,0],kind=kind,n=mask.sum(),flags=over[i,mask].sum(),wins=(V[i,target]>V[i,mask]).sum(),mean=round(float(V[i,mask].mean()),4),target=round(V[i,target],4)))
  groups.append(dict(end=end,selected=len(use),available=len(inds),hits=int(over[use,target].sum()),rate=ratio(over[use,target]),rank=md([r['percentile'] for r in details]),nctrl=int(ctr.sum()),alerts=int(select(candidate).sum()),ctrlRate=ratio(select(candidate)),stationRate=ratio([np.mean(over[i,m]) for i,m in zip(use,ctr)]),stationsAny=sum(int(st['neg_flags']>0) for st in details),nphase=select(nominal).size,phaseRate=ratio(select(nominal)),nstep=select(nuisance).size,stepRate=ratio(select(nuisance))))
  for j,off in enumerate(offsets):
   ij=np.array([i for i in use if ok[i,j]],int)
   if not len(ij):continue
   ranks=[]
   for i in ij:
    cm=ok[i]&candidate;cm[j]=False
    if cm.any():ranks.append(percentile(V[i,j],V[i,cm]))
   offsetrows.append(dict(end=end,offset=off,n=len(ij),ctrl=int(candidate[j]),step=int(nuisance[j]),phase=int(nominal[j]),hits=int(over[ij,j].sum()),rate=ratio(over[ij,j]),median=md(V[ij,j]),rank=md(ranks)))
  for start in range(lo,hi+1,4):
   chunk=[i for i in use if start<=ds['km'][i,0]<start+4]
   if not chunk:continue
   o=over[chunk];m=ok[chunk]&candidate
   blockrows.append(dict(end=end,start=start,n=len(chunk),hit=int(o[:,target].sum()),tested=int(m.sum()),controls=int(o[m].sum()),rate=ratio(o[m]),worst_run=max(np.sum(o&m,axis=0))))
 tag='dev_' if train else ''
 for name,entries in [('stations',rows),('matches',pairrows),('summary',groups),('offsets',offsetrows),('segments',blockrows)]:write(tag+name,entries)
 matched=[]
 for kind in ['all','same_tile','any_tile','nominal','brightness','same_edge']:
  for end in (['train'] if train else ['NE','SW','pooled']):
   a=[r for r in pairrows if r['kind']==kind and (end=='pooled' or r['end']==end)]
   n=sum(r['n'] for r in a)
   matched.append(dict(kind=kind,end=end,eligible=len(a),comparisons=n,shareBeaten=round(sum(r['wins'] for r in a)/n,4) if n else '',fractionFlagged=round(sum(r['flags'] for r in a)/n,4) if n else '',stationMeanWin=ratio([r['wins']/r['n'] for r in a])))
 write(tag+'matched',matched)
 if not train:
  bykey={(r['offset'],r['end']):r for r in offsetrows}
  hits=[k for k in offsets if abs(k)>=1000 and all((k,t) in bykey and bykey[k,t]['n']>=10 and bykey[k,t]['rate']>=.8 and bykey[k,t]['rank']>=.9 for t in ['NE','SW'])]
  checks=dict(train=model['stations']>=24,samples=all(r['selected']>=10 for r in groups),sensitivity=all(r['rate']>=.8 for r in groups),percentile=all(r['rank']>=.9 for r in groups),control=all(r['ctrlRate']<=.1 for r in groups),phase=next(r['fractionFlagged'] for r in matched if r['kind']=='nominal' and r['end']=='pooled')<=.1,same_tile=all(r['eligible']>=10 and r['shareBeaten']>=.8 for r in matched if r['kind']=='same_tile'),any_tile=all(r['eligible']>=10 and r['shareBeaten']>=.8 for r in matched if r['kind']=='any_tile'),replicas=len(hits)==0)
  write('gates',[dict(rule=k,passed=int(v)) for k,v in checks.items()])
  print('Passing preselected gates:',all(checks.values()),checks)
  print('Negative controls with target-like performance at both ends:',hits)
if __name__=='__main__':
 evaluate(True);evaluate(False)
