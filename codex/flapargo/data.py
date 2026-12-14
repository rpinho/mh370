from ocean import *
import re,struct
from netCDF4 import Dataset
from scipy.interpolate import RegularGridInterpolator as Grid
ref=dt.datetime(2014,3,1)
epoch=dt.datetime(1950,1,1)
def stamp(juld):
 if np.ma.is_masked(juld):return ''
 return (epoch+dt.timedelta(seconds=round(float(juld)*86400))).isoformat()
def utc(h):return (ref+dt.timedelta(seconds=round(float(h)*3600))).isoformat()
def write(n,out):
 with open(n+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=out[0].keys(),lineterminator='\n');w.writeheader()
  for r in out:w.writerow({k:(round(float(v),7)if isinstance(v,(float,np.floating))else v) for k,v in r.items()})
def getfixes():
 fixes=[];titles=[];seen=set();files=[]
 for p in sorted({Path('../raw')/Path(name).name for r in csv.DictReader(open('select.csv')) for name in r['traj'].split()}):
  with Dataset(p)as f:
   t=f['JULD'][:];x=f['LONGITUDE'][:];y=f['LATITUDE'][:]
   hours=(t-(ref-epoch).days)*24
   mask=((hours>=144)&(hours<576)&(abs(x)<999)&(abs(y)<91)).filled(False)
   ids=[i for i in np.flatnonzero(mask)if dist(x[i],y[i])<=500]
   files.append(dict(file=p.name,dated=int(mask.sum()),inbound=len(ids),code_present=int('MEASUREMENT_CODE'in f.variables)))
   if not ids:continue
   assert f['JULD'].units.startswith('days since 1950-01-01')
   assert f['POSITIONING_SYSTEM'][:].tobytes().strip()==b'ARGOS'
   num=p.name.split('_')[0]
   for c in np.unique(f['CYCLE_NUMBER'][:][ids]):
    if (num,c)in seen:continue
    seen.add((num,c))
    j=np.flatnonzero(f['CYCLE_NUMBER_INDEX'][:]==c)[0]
    assert f['CYCLE_NUMBER_INDEX'][j+1]==c+1
    times={k:stamp(f['JULD_'+k][j+(k=='DESCENT_START')])for k in ('ASCENT_END','TRANSMISSION_START','FIRST_LOCATION','LAST_LOCATION','TRANSMISSION_END','DESCENT_START')}
    park=f['REPRESENTATIVE_PARK_PRESSURE'][j]
    g=[]
    for i in ids:
     if f['CYCLE_NUMBER'][i]!=c:continue
     assert f['MEASUREMENT_CODE'][i]==703 and f['JULD_STATUS'][i]==b'4'
     a=f['JULD_ADJUSTED'][i]
     adj=not np.ma.is_masked(a)and f['JULD_ADJUSTED_QC'][i]==b'1'
     tt=a if adj else t[i]
     assert times['ASCENT_END']<=times['TRANSMISSION_START']<=stamp(tt)<=times['DESCENT_START']
     if times['TRANSMISSION_END']:assert stamp(tt)<=times['TRANSMISSION_END']
     assert np.ma.is_masked(f['PRES'][i])
     cl=int(f['POSITION_ACCURACY'][i]);qc=int(f['POSITION_QC'][i]);jq=int(f['JULD_QC'][i])
     g.append(dict(id=num,cycle=c,time=stamp(tt),hour=(tt-(ref-epoch).days)*24,adjusted=int(adj),raw_time=stamp(t[i]),lon=x[i],lat=y[i],km=dist(x[i],y[i]),pos_qc=qc,time_qc=jq,cls=cl,keep=int(qc==jq==1 and cl in (1,2,3)),ellipse=''))
    assert times['FIRST_LOCATION']==g[0]['time'] and times['LAST_LOCATION']==g[-1]['time']
    if '_D' in p.name:
     with Dataset(str(p).replace('_Dtraj','_Rtraj'))as alt:
      for r in g:
       ix=np.flatnonzero(((alt['MEASUREMENT_CODE'][:]==703)&(alt['CYCLE_NUMBER'][:]==c)&(abs(alt['LONGITUDE'][:]-r['lon'])<1e-5)&(abs(alt['LATITUDE'][:]-r['lat'])<1e-5)&(abs(alt['JULD'][:]-((ref-epoch).days+r['hour']/24))<60/86400)).filled(False))
       if len(ix)==1:
        major=alt['AXES_ERROR_ELLIPSE_MAJOR'][ix[0]]
        if not np.ma.is_masked(major):r['ellipse']=float(major)
    titles.append(dict(file=p.name,cycle=c,count=len(g),kept=sum(k['keep']for k in g),park='' if np.ma.is_masked(park)else park,**times))
    fixes.extend(g)
 write('files',files);write('timing',titles);write('fixes',fixes)
def raw(n):return (Path('../raw')/n)
def decode(name,types):
 b=raw(name).read_bytes().split(b'Data:\n')[1];out=[]
 for k in types:
  n,m=struct.unpack_from('>ii',b);assert n==m>0
  a=np.frombuffer(b,'>'+k,n,8);b=b[8+a.nbytes:];out.append(a.astype(float))
 assert not b
 return out
def hycom(day):
 z,y,x,t=axes()
 assert list(z[:4])==[0,2,4,6]
 a=raw('hydas').read_text();assert 'hours since 2000-01-01' in a and 'scale_factor 0.001;' in a
 u,v=decode(f'hy{day}',['i4','i4'])
 t=t-(ref-dt.datetime(2000,1,1)).days*24
 ti=t[(t>=(day-1)*24-6)&(t<=day*24+36)]
 vel=np.stack([u,v],-1).reshape(len(ti),4,138,63,2)*.001
 assert np.max(abs(vel))<3
 return Grid((ti,z[:4],y[975:1113],x[3400:3463]),vel)
def bran():
 out=[]
 for c in 'uv':
  a=raw('br'+c+'das').read_text();assert 'days since 1979-01-01' in a and '3.051851E-4' in a
  v,t,z,y,x=decode('br'+c,['i4']+['f8']*4)
  t=(t-(ref-dt.datetime(1979,1,1)).days)*24
  assert np.array_equal(t,np.arange(16)*24+156)and list(z)==[2.5,7.5]
  out.append(v.reshape(len(t),2,len(y),len(x)))
 vel=np.stack(out,-1)*.0003051851;assert np.max(abs(vel))<3
 return Grid((t,z,y,x),vel)
def wind():
 out=[]
 for c in 'uv':
  assert 'hours since 1800-01-01' in raw('wd'+c+'das').read_text()
  s=raw('wd'+c).read_text()
  t,y,x=[np.fromstring(row,sep=',') for row in re.findall(r'\.(?:time|lat|lon)\[\d+\]\n([^\n]+)',s)]
  t=t-(ref-dt.datetime(1800,1,1)).days*24
  assert np.all(np.diff(t)==6)
  a=np.full((len(t),len(y),len(x)),np.nan)
  for i,j,line in re.findall(r'^\[(\d+)\]\[(\d+)\], (.+)$',s,re.M):
   a[int(i),int(j)]=np.fromstring(line,sep=',')
  out.append(a)
 vel=np.stack(out,-1);assert np.max(abs(vel))<50
 return Grid((t,y,x),vel)
if __name__=='__main__':getfixes();bran();wind();hycom(9)
