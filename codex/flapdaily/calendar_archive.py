from archived import *

import calendar as cal
def run():
 decode();rows=[];arr={};ref=official()
 M=np.load('nominal.npz');xx,yy=np.meshgrid(M['lon'],M['lat']);S=M['official_interval_only'];R=(xx>=90)&(yy>-36)&(xx<100)
 tests=[];plans=[];z=[]
 for f in sorted(Path('raw').glob('2014*.pdf')):
  label=f.name[:10].replace('_','-');day=dt.date.fromisoformat(label)
  k=(day-dt.date(2014,3,28)).days
  d,ax,a,dx,dy=read(f)
  text=' '.join(d[0].get_text().split())
  assert 'Map prepared:' in text and d.metadata['creator'].startswith('Esri ArcMap')
  un='cumulative'in f.name
  if not un:
   plan,_,_=planned(f)
   secondary,_=extract(76+k*4)
   plans.append(dict(day=label,km2=area(plan),table=ref[k]['km2'],south_bound=plan.bounds[1],frac_S1_in_plan=area(secondary&plan)/area(secondary),frac_plan_in_S1=area(secondary&plan)/area(plan)))
   assert plan.bounds[3]<-26 and plan.bounds[2]<105
   arr['plan_'+label]=sh.intersects_xy(plan,xx,yy)
   continue
  print(f.name,text[-260:])
  datepairs=re.findall(r'(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) (\d{1,2}) (March|April) 2014',text)
  pairs=[(dt.datetime.strptime(f'{dd} {mm} 2014','%d %B %Y').date(),wk)for wk,dd,mm in datepairs]
  if len(pairs)!=2 or not any(q[0]==day-dt.timedelta(days=1)for q in pairs)or '(planned)'not in text:
   print('invalid label',pairs);continue
  flags=','.join(q.isoformat()for q,w in pairs if q.strftime('%A')!=w)
  t=day-dt.timedelta(days=1);label=t.isoformat()
  rows.append(dict(file=f.name,retrospective_end=label,weekday_conflict=flags,max_error_pdf_point=max(dx,dy),source=next(v.split()[-1]for v in Path("raw/retrieved.txt").read_text().splitlines()if v.startswith(f.name))))
  r,g,b=[nd.map_coordinates(c.astype(float),[-0+yy*ax[1,0]+ax[1,1],xx*ax[0,0]+ax[0,1]],order=1)for c in a.transpose(2,0,1)]
  for th in [85,90,95]:
   v=R&(r>th)&(r+70>b)&(r<212)
   L,n=nd.label(v,np.ones((3,3)))
   v=v&(np.bincount(L.ravel())[L]>8)
   arr['through_'+label+'_'+str(th)]=v
   B=S&(yy< -34.5);V=v&(yy< -34.5)
   m=M['mask'][:k,2].any(0)
   tests.append(dict(end=label,threshold=th,cells=v.sum(),south34_5=V.sum(),within_old=(v&S).sum(),southern_matching=(B&V).sum(),southern_april1=(V&M['mask'][4,2]).sum(),iou_S1=(m&v).sum()/max(1,(m|v).sum())))
  z.append(label)
 save('official_archive',rows);save('official_sensitivity',tests);save('official_planned',plans)
 np.savez_compressed('official.npz',lat=M['lat'],lon=M['lon'],region=R,**arr)
if __name__=='__main__':run()
