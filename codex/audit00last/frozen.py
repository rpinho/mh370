from heights import *
from sweep import addcase
import path, immediate
from counts import read
from scipy.interpolate import CubicHermiteSpline
from pyproj import Transformer
def cases():
 path.change=70020.
 saved=[q for q in read('stock')if q['pre'] and q['final4'] and q['polar500']>=0]
 assert [v['id'] for v in saved]==[432,433]
 for v in saved:
  q=read('bridge')[int(v['id'])]
  assert q['id']==v['id'] and q['mach']==v['mach']
  ts=np.unique(np.r_[events,np.arange(start,67800.,2.),np.arange(67800.,anchor+60,20.)])
  yield 'direct',q,immediate.bridge(ts,q['fl'],q['mach'],q['steer'],q['turn'],'bridge')
 for q in read('boundary'):
  if q['limit']==60 and q['passes'] and q['polar500']>=0:
   tag=addcase(q['family'],q['hold'])
   yield 'hold',q,path.route(tag,q['rate'],q['mode'],.5,q['fl'],q['mach'],q['steer'],q['dur'],q['delay'])
def corrected(p,name,dt):
 # Derivative along the existing track from pressure altitude and horizontal interpolation.
 z=adjust(p,name)
 h=CubicHermiteSpline(p['ts'],p['h'],p['vz'])
 def at(u):
  ts=np.clip(p['ts']+u,p['ts'][0],p['ts'][-1])
  w={k:np.interp(ts,p['ts'],p[k])for k in ['lat','lon']}
  return adjust(dict(ts=ts,h=h(ts),**w),name)['h']
 return z|{'vz':(at(dt)-at(-dt))/(2*dt)}
tf=Transformer.from_crs(4979,4978,always_xy=True)
def independent(p,i):
 x,y,h,e,n,v,s=[p[k][i]for k in ['lon','lat','h','ve','vn','vz','ts']]
 a,b=np.radians([x,y])
 E=np.array([-np.sin(a),np.cos(a),0])
 U=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)])
 V=e*E+n*np.cross(U,E)
 plane=np.array(tf.transform(x,y,h));ground=np.array(tf.transform(x,y,0))
 ideal=42164000*np.array([np.cos(np.radians(64.5)),np.sin(np.radians(64.5)),0])
 perth=np.array([-2368800,4881100,-3342000])
 def distances(dt):
  sat=t.SAT_EPHEM.pos_vel_km(s+dt)[0]*1000.
  return np.array([np.linalg.norm(sat-plane-(V+v*U)*dt),np.linalg.norm(sat-perth),np.linalg.norm(ideal-ground-V*dt)])
 rates=(distances(.1)-distances(-.1))/.2
 return distances(0)[:2].sum()*2e6/299792458.-495679,150+t.SAT_EPHEM.afc_hz(s)-np.dot(rates,[1646652500,3615152500,-1646652500])/299792458.
def run():
 raw=[r for r in read('early_log')if not r['continue_flag']]
 assert len(raw)==len(log)==8 and all(x['t']==y['clock'] and x['bfo']==ef[i] and x['bto']==float(y['raw_us']) for i,(x,y)in enumerate(zip(raw,log)))
 widths=immediate.e.width;pick=[2,3,4,5,7]
 out=[];signal=[];checks=[]
 for kind,q,p in cases():
  for name in ['native','R1','R2']:
   tag=dict(kind=kind,id=int(q['id']),height=name)
   z=p if name=='native' else corrected(p,name,.1)
   err=timing(z,etime)-et;df=freq(z,etime)-ef
   late=timing(z,B)-t.BTO_ARC_OBS_US[1:6]
   j=indices(z,etime)
   a,b=np.array([independent(z,k)for k in j]).T
   check=dict(**tag,max_us=max(abs(a-et-err)),max_hz=max(abs(b-ef-df)),step_hz=0.,stored_us='',stored_hz='')
   if name=='native':
    check.update(stored_us=max(abs(err[i]-q['t'+str(i)]) for i in range(8)),stored_hz=max(abs(df[i]-q['f'+str(i)])for i in range(8)))
   else:check['step_hz']=max(abs(freq(corrected(p,name,.025),etime)-ef-df))
   checks.append(check)
   low=-widths-err;high=widths-err
   cold={tau:df-df[1]*np.exp(-(etime-etime[1])/tau) for tau in [40,54.2,70]}
   for i,k in enumerate(j):
    signal.append(dict(**tag,utc=log[i]['clock'],h=z['h'][k],vz=z['vz'][k],lat=z['lat'][k],lon=z['lon'][k],residual_us=err[i],residual_hz=df[i],adjusted_hz=cold[54.2][i]if i>1 else ''))
   out.append(dict(**tag,req=err[0],ack=err[1],first=err[2],lower=np.nanmax(low),upper=np.nanmin(high),r1200_upper=np.nanmin(high[1:]),ordinary_upper=min(high[pick]),worst=max(abs(err[pick])),rms26=rms(late),max26=max(abs(late)),all58_lo=max(np.nanmax(low),-58-min(late)),all58_hi=min(np.nanmin(high),58-max(late)),maxraw=max(abs(df[pick])),**{'tau'+str(s):max(abs(y[pick]))for s,y in cold.items()},**{'arc'+str(i+2):x for i,x in enumerate(late)}))
 assert len(out)==18
 wr('epochs',signal);wr('summary',out);wr('verification',checks)
 for r in out:
  print(r['id'],r['height'],*np.round([r[k]for k in ['lower','upper','rms26','max26','maxraw','tau40','tau54.2','tau70']],3))
 for k in ['max_us','max_hz','step_hz','stored_us','stored_hz']:print(k,max(v[k]for v in checks if v[k]!=''))
if __name__=='__main__':run()
