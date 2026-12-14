from forecast import *
import calendar
def read(name):
 y=int(name[1:5]);m=int(name[5:])
 if name[1:]=='201409':
  t,a,lat,lon=unpack(name,(Path('../../flapnative/validated')/name).read_bytes())
  return (t*24+H).astype(int),a[:,250:291,235:276]
 p=Path('subset')/name
 header,b=p.read_bytes().split(b'Data:\n',1)
 assert ('Int16 '+name[0]+'[').encode() in header
 j=0;out=[]
 for k in ['>i4','>f8','>f8','>f8','>f8']:
  a,c=np.frombuffer(b,'>i4',2,j);j+=8;assert a==c and a>0
  x=np.frombuffer(b,k,a,j);j+=x.nbytes;out.append(x)
 f,stamp,depth,lat,lon=out
 assert len(b)==j and depth.tolist()==[2.5]
 d=(dt.date(y,m,1)-dt.date(1979,1,1)).days+.5+np.arange(calendar.monthrange(y,m)[1])
 assert np.array_equal(stamp,d)
 assert np.allclose(lat,-23+.1*np.arange(41),atol=.00001,rtol=0)
 assert np.allclose(lon,53.5+.1*np.arange(41),atol=.00001,rtol=0)
 assert f.min()>=-32768 and f.max()<=32767
 h=(stamp+(dt.date(1979,1,1)-dt.date(1970,1,1)).days)*24
 return h.astype(int),f.reshape(-1,41,41)
def load_data():
 history={};mask=read('u201409')[1][0]==-32768
 tab=[]
 for name,url in pairs():
  p=Path('subset')/name
  if name[1:]=='201409':p=Path('../../flapnative/validated')/name
  assert p.is_file(),name
  t,x=read(name)
  tab.append([name,'2020'if name[1:5]<'2010'else '2023',int(np.sum(mask!=(x[0]==-32768))),p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),url if p.parent.name=='subset'else str(p)])
  assert np.all((x==-32768)==(x[0]==-32768))
  if name[0]=='u':u=x;times=t
  else:
   assert np.array_equal(times,t)and np.array_equal(u==-32768,x==-32768)
   values=np.stack([u,x],-1).astype('f');values[values==-32768]=np.nan;values*=.0003051851
   for h,v in zip(t,values):history[int(h)]=v
 save('sources','name version mask_diff bytes sha256 source',tab)
 return history
def run_history():
 paths=getraw();history=load_data();r=np.random.default_rng(91312)
 starts=list(csv.DictReader(open('historical.csv')))
 data=[];nulls=defaultdict(list)
 for row in starts:
  if row['dry']=='0':continue
  h=int(row['hour']);k=row['id'];d=(h-12)//24*24+12
  days=np.array([d,d+24])
  if h==d and d+24 not in history:days=np.array([d-24,d])
  times=np.array(sorted(i for i in history if (i-H)*(d-H)>=0 and abs(i-d)<=24*25))
  block=np.stack([history[int(day)] for day in times])
  assert (np.diff(times)==24).all()
  def trial(b,kind):
   loc,lost=paths[k,b]
   obs=delta(loc,paths[k,b+6][0]);prev=delta(paths[k,b-6][0],loc)
   status,n,c=fit(block,loc,.1,53.5,-23)
   if status!=(kind=='dry'):return False
   ii=np.flatnonzero(times<=b)[-1]
   f=(b-times[ii])/24
   if f and ii+1==len(times):return False
   def interp(v):return v[ii]*(1-f)+v[(ii+1)%len(times)]*f
   pred=np.stack([np.zeros(2),interp(n),interp(c),prev])
   data.append(['Reunion','native',kind,k,b,*errors(pred,obs),int(lost),h])
   if kind=='dry':
    # Shift along the contiguous block of daily currents, holding the subday phase fixed.
    seq=n[:-1]*(1-f)+n[1:]*f
    nulls[k].append((errors(interp(n),obs),errors(seq,obs)))
   return True
  assert row['previous']=='1'
  if not trial(h,'dry'):print('unmatched dry mask or date',k,h);continue
  # Match to nearest wet time from same ID, up to 2 days either side, earlier on ties.
  candidates=sorted([int(a['hour'])for a in starts if a['id']==k and a['dry']=='0'and a['previous']=='1' and abs(int(a['hour'])-h)<=48 and int(a['hour'])>=times[0]],key=lambda b:(abs(b-h),b))
  for candidate in candidates:
   if trial(candidate,'wet'):break
 save('history','site grid rule id hour zero nearest corner previous lost index_hour',data)
 stats('extension',data)
 null=[];actual=[]
 for k in sorted(nulls):
  a=np.mean([q for q,g in nulls[k]])
  phase=r.random(8192)
  b=np.mean([g[np.floor(phase*len(g)).astype(int)]for _,g in nulls[k]],axis=0)
  actual.append(a);null.append(b)
 avg=np.mean(null,axis=0);score=np.mean(actual)
 save('shuffle','ids score q025 q500 q975 lower trials',[[len(nulls),score,*np.quantile(avg,[.025,.5,.975]),sum(avg<=score),len(avg)]])
 print('observed',score,'date shifts lower',sum(avg<=score),'of',len(avg))
if __name__=='__main__':run_history()
