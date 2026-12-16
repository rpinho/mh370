"""Post-filter ground-velocity injections. This does not model propagation from any source."""
from wave import *
from scipy.signal import butter,sosfiltfilt,lfilter
def packet(rng,fs,n,duration):
 k=int(fs*duration)
 a=rng.normal(size=(n,k+2*fs))
 a=sosfiltfilt(butter(4,[1.1,4.9],fs=fs,btype='bandpass',output='sos'),a)[:,fs:-fs].copy()
 a*=np.hanning(k)
 return a/np.sqrt(np.mean(a**2,axis=1))[:,None]
def back(q):
 _,tr=load(q);fs=int(tr.stats.sampling_rate)
 x=band(tr,1,5);tm=tr.times('timestamp')-time
 y=x/mad(x[tm<0]);v=y**2;v[0]=0
 a,b=[lfilter([1/(k*fs)],[1.,1/(k*fs)-1],v)for k in (10,120)]
 r=recursive_sta_lta(y,10*fs,120*fs)
 assert np.max(abs(a[120*fs:]/b[120*fs:]-r[120*fs:]))<1.e-9
 return tm,y,fs,a,b,r
def trial(x,fs,a,b,j,signal):
 loc=j[:,None]+np.arange(signal.shape[1])
 v=(x[loc]+signal)**2
 out=[]
 for c,k in [(a,10),(b,120)]:
  r=1./(k*fs)
  out.append(lfilter([r],[1,r-1],v,axis=1,zi=(1-r)*c[j-1,None])[0])
 return out[0]/out[1]
def run():
 rng=np.random.default_rng(370);out=[];hist=[]
 for q in sites:
  if q['station'] not in ['PAF','RER']:continue
  tm,y,fs,a,b,r=back(q)
  g=next(x['arc7_geometry']for x in source['stations']if x['id']==q['id'])
  begin,end=np.array(g['t_window_epoch'])-time
  s=y[(tm>=begin)&(tm<=end)]
  rms=np.sqrt(np.convolve(s*s,np.ones(5*fs)/(5*fs),'valid'))
  hist.append(dict(id=q['id'],n=len(s),point5=sum(abs(s)>=5),peak_sample=max(abs(s)),peak5s=max(rms),median5s=np.median(rms)))
  n=256
  # Common placement bank for duration and shape comparisons on each station.
  j=np.searchsorted(tm,rng.uniform(begin,end-90,n))
  for duration in (1,5,15,30,60,90):
   u=packet(rng,fs,n,duration)
   for k in (0,2,3,4,5,6,8):
    m=trial(y,fs,a,b,j,u*k);peak=m.max(axis=1)
    out.append(dict(id=q['id'],duration=duration,scale=k,criterion='rms',n=n,hits=sum(peak>=3.5),p10=np.quantile(peak,.1),median=np.median(peak),p90=np.quantile(peak,.9)))
    if k==5:
     for t in [0,3,15]:
      x=y.copy();x[j[t]:j[t]+u.shape[1]]+=k*u[t]
      c=recursive_sta_lta(x,fs*10,fs*120)
      assert np.max(abs(c[j[t]:j[t]+u.shape[1]]-m[t]))<1.e-9
   for mode,arr in [('equal_energy',u*5*np.sqrt(5/duration)),('peak',u*5/np.max(abs(u),axis=1)[:,None])]:
    peak=trial(y,fs,a,b,j,arr).max(axis=1)
    out.append(dict(id=q['id'],duration=duration,scale=5,criterion=mode,n=n,hits=sum(peak>=3.5),p10=np.quantile(peak,.1),median=np.median(peak),p90=np.quantile(peak,.9)))
 wr('injections',out);wr('observed',hist)
if __name__=='__main__':run()
