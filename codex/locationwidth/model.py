from pathlib import Path
import os,sys,ctypes as ct,numpy as np,csv,math,re
root=Path(os.environ.get('BASE','..')).resolve()
sys.path.insert(0,str(root/'fastcheck'))
from signals import obs,DELTA,PREV,FPM,K,D,walk
from glide import Model,simulate,trace
lib=ct.CDLL(os.environ.get('SO','../walk.so'))
v=np.ctypeslib.ndpointer(dtype='f8',flags=['C_CONTIGUOUS']);i=ct.c_int
lib.fly.argtypes=[v,v,v,i,v,i,ct.c_double,ct.c_double,np.ctypeslib.ndpointer(dtype='i4'),v,i]
lib.lookup.argtypes=[v,v,v,i,v]
cont=lambda a:np.ascontiguousarray(a,dtype=float)
sites={'A':(92.69278,-34.81045),'12062':(92.67003282810256,-34.832348818234294),'13102':(92.40658142440816,-34.95072296557986)}
def ncep(name):
 out=[]
 for var in ['hgt','uwnd','vwnd']:
  txt=(root/'reach25'/(name+'_'+var+'.txt')).read_text()
  t,p,y,x=[np.fromstring(a,sep=',') for a in re.findall(r'\.(?:time|level|lat|lon)\[\d+\]\n([^\n]+)',txt)]
  assert np.array_equal(t,[1877472,1877478]) and np.array_equal(p,[1000,925,850,700,600,500])
  value=np.full((2,6,5,6),np.nan)
  for ii,j,k,r in re.findall(r'^\[(\d+)\]\[(\d+)\]\[(\d+)\], (.+)$',txt,re.M):
   value[int(ii),int(j),int(k),:]=np.fromstring(r,sep=',')
  assert np.isfinite(value).all()
  out.append(value)
 return pack(np.array(out)[:,:,:,::-1,:],x,y[::-1],21600)
def pack(a,x,y,span):
 assert np.all(np.diff(x)==np.diff(y)[0]) and np.all(np.diff(y)==np.diff(x)[0]) and np.diff(x)[0]>0
 assert np.all(np.diff(a[0],axis=1)>0)
 return cont(a.transpose(1,3,4,2,0)),cont([len(x),len(y),a.shape[2],x[0],y[0],x[1]-x[0],span])
def winds():
 a=np.load('wind.npz');z=a['a'].astype('f8');z[0]/=9.80665
 assert a['time'].tolist()==[1000896,1000897] and a['level'][0]==1000
 return dict(still=(np.zeros(1),np.zeros(7)),R1=ncep('R1'),R2=ncep('R2'),ERA5=pack(z,a['x'],a['y'],3600))
def rows(f):return list(csv.DictReader(open(f)))
def templates():
 old=rows(root/'fastcheck/examples.csv')
 for r in rows(root/'reach25/envelopes.csv'):
  sec=int(r['seconds'])
  q=Model(tas=233,h=1900,heading=0,turn=26,roll=10,recovery=16,glide=float(r['glide']))
  post=trace(q,5.,simulate(q,5.,.15),.06)
  assert abs(post[-1,0]-DELTA-sec)<.001 and post[:,12].max()<330 and post[:,11].max()<.85 and post[:,10].max()<1.2 and post[:,9].min()>.1 and post[:,9].max()<2
  for j,tag in enumerate('AB'):
   a=np.loadtxt(root/'fastcheck'/('path_'+tag+'.csv'),delimiter=',',skiprows=1)
   a=a[a[:,0]<0,:7]
   hd=float(old[j]['heading_deg']);a[:,3]-=hd;e,n=a[:,4:6].T.copy()
   a[:,4],a[:,5]=e*np.cos(hd*D)-n*np.sin(hd*D),e*np.sin(hd*D)+n*np.cos(hd*D)
   yield sec,tag,np.vstack([a,post[:,:7]])
def fly(w,p,tab,heads,skip=8,passes=2):
 t=tab[:,0];idx=np.array([np.argmin(abs(t-x))for x in [-PREV,0,DELTA]])
 assert max(abs(t[idx]-[-PREV,0,DELTA]))<1.e-6
 keep=np.unique(np.r_[np.arange(0,len(t),skip),idx,len(t)-1]);ids=np.searchsorted(keep,idx).astype('i4')
 path=cont(tab[keep][:,[0,1,4,5]]);out=np.empty((len(heads),3,4))
 status=lib.fly(*w,path,len(path),cont(heads),len(heads),*p,ids,out,passes)
 assert status==0,status
 sig=[]
 for ha,sample in zip(heads,out):
  line=[]
  for j,(x,y,u,vv)in zip(idx,sample):
   tt,h,tas,angle,_,_,sink=tab[j];hd=(angle+ha)*D
   speed=math.sqrt((tas*K)**2-(sink*FPM)**2)
   line.extend(obs(tt,x,y,h,speed*math.sin(hd)+u,speed*math.cos(hd)+vv,sink*FPM)[:2])
  sig.append(line)
 return np.array(sig),out
def score(o,mode):
 a,b,s,t=(18400,18380,63.,43.)if mode=='DST'else (18422,18387,94.,30.)
 err=o-[18040,252,a,182,b,-2]
 z=(err[...,2]/s**2+err[...,4]/t**2)/np.sqrt(s**-2+t**-2)
 return np.maximum(abs(z),np.max(abs(err)/[29,7,s,13,t,13],axis=-1))
