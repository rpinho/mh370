from degrade import *
def panel():
 names=labels[kid.astype(int)]
 ids=np.where((moon>10000)&(np.isin(names,['Rondo','Benggala','Breueh','Perak','candidate']))&(scan==0))[0]
 control=[]
 for idx in ids:
  m,n=np.mgrid[6:85,6:85]
  ok=(np.hypot(m-45,n-45)>=12)&((u[idx]+m-45)%16==9)
  i,j=m[ok],n[ok]
  a=A[idx,i[:,None,None]+R,j[:,None,None]+C]
  keep=np.isfinite(a).all(axis=(1,2))
  a=a[keep];b,means,s=scale(a)
  keep=(abs(means-.266)<.1)&(s>.03)&(s<.10)
  valid=np.where(np.isfinite(A[idx,i[:,None,None]+R,j[:,None,None]+C]).all(axis=(1,2)))[0][keep]
  for item,iy,ix in zip(b[keep],i[valid],j[valid]):
   control.append((idx,iy,ix,item[3:8,3:8]))
 assert len(control)==5788
 return control
def run():
 ctl=panel()
 target=A[sel('candidate',66),40:51,40:51]
 tc,th,tv,tn=signal(target)
 cols=np.stack([a[-1]for a in ctl])
 points=np.array([(a[0],a[1],a[2])for a in ctl])
 raw=[(int(day[h]),int(u[h]+i-45),int(v[h]+j-45))for h,i,j in points]
 unique={}
 for k,key in enumerate(raw):
  if key in unique:assert np.array_equal(cols[k],cols[unique[key]])
  else:unique[key]=k
 selected=[];seen={}
 for d,i,j in sorted(unique):
  if j>=seen.get((d,i),-11)+11:selected.append(unique[d,i,j]);seen[(d,i)]=j
 modes={'all':np.arange(len(cols)),'unique':np.array(list(unique.values())),'disjoint':np.array(selected),'day66':np.array([ix for (d,i,j),ix in unique.items()if d==66])}
 assert len(unique)<len(cols)
 data=list(csv.DictReader(open('radius.csv')))
 trials=[];done=set()
 for r in data:
  key=r['day'],r['I'],r['J']
  if r['name']=='candidate' or r['main']!='1' or key in done:continue
  done.add(key)
  h=sel(r['name'],int(r['day']))
  iy,ix=int(r['I'])-int(u[h])+45,int(r['J'])-int(v[h])+45
  img=scale(A[h,iy-5:iy+6,ix-5:ix+6])[0][3:8,3:8]
  sim=cols+tc*img[None,:,:]/img[2,2]
  good=(sim[:,2,2]==sim.max(axis=(1,2)))&(sim[:,2,2]>=8)&(sim[:,2,2]<20)
  low=(sim[:,2,1]+sim[:,2,3])*.5<=th
  high=sim[:,radius[3:8,3:8]==1].max(axis=1)>=tn
  for mode,idx in modes.items():
   trials.append(dict(name=r['name'],day=r['day'],subset=mode,n=len(idx),accepted=sum(good[idx]),lows=sum((low&good)[idx]),highs=sum((high&good)[idx]),both=sum((low&high&good)[idx])))
 save('unique',trials)
 for mode in modes:
  ix=[q for q in trials if q['subset']==mode]
  print('panel',mode,*[sum(r[k]for r in ix)for k in ('n','accepted','lows','highs','both')])
 witnessed=[]
 rows=[]
 for yr in [56,58,59,60,61,62,64,65,66]:
  h=sel('s_4548',yr)
  temp=scale(A[h,40:51,40:51])[0][3:8,3:8]
  assert np.isfinite(temp).all()
  inside=2<=u[h]%16<=13
  for orient,shape in [('native',temp),('swapped',temp.T)]:
   chip=shape/shape[2,2]*tc
   sim=cols+chip
   center=sim[:,2,2]
   good=(center==sim.max(axis=(1,2)))&(center>=8)&(center<20)
   low=(sim[:,2,1]+sim[:,2,3])*.5<=th
   high=sim[:,radius[3:8,3:8]==1].max(axis=1)>=tn
   for mode,ix in modes.items():
    art=dict(day=yr,inside=int(inside),axis=orient,subset=mode,n=len(ix),accepted=sum(good[ix]),lows=sum((low&good)[ix]),highs=sum((high&good)[ix]),both=sum((low&high&good)[ix]))
    rows.append(art)
   for k in np.where(good&low&high)[0]:
    ht,i,j=points[k]
    witnessed.append(dict(day=yr,axis=orient,panel=labels[int(kid[ht])],doy=int(day[ht]),I=int(u[ht]+i-45),J=int(v[ht]+j-45),disjoint=int(k in selected)))
 save('variants',rows);save('cases',witnessed)
 # Make even one counterexample replayable without low-level assumptions.
 print('Template witnesses',len(witnessed),len(set((r['doy'],r['I'],r['J'])for r in witnessed)))
 for orient in ('native','swapped'):
  for mode in modes:
   ix=[q for q in rows if q['axis']==orient and q['subset']==mode]
   print(orient,mode,*[sum(r[k]for r in ix)for k in ('n','accepted','lows','highs','both')])
if __name__=='__main__':run()
def regression():
 def data(fn):return list(csv.DictReader(open(fn+'.csv')))
 rows=data('unique')
 assert len(rows)==200
 agg=lambda rows,mode:(sum(int(r['accepted'])for r in rows if r['subset']==mode),sum(int(r['both'])for r in rows if r['subset']==mode))
 assert agg(rows,'all')==(276925,7)
 assert agg(rows,'unique')==(211566,6)
 assert agg(rows,'disjoint')==(24210,0)
 assert agg([r for r in data('variants')if r['axis']=='native'],'unique')==(39098,1)
 witnesses=[r for r in data('cases')if r['axis']=='native']
 assert len(witnesses)==2 and len({(r['doy'],r['I'],r['J'])for r in witnesses})==1
 assert all((r['day'],r['doy'],r['I'],r['J'])==('61','61','585','1217')for r in witnesses)
 print('Overlap regression passed.')
if __name__=='__main__':regression()
