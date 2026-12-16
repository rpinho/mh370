"""Seventeen-station post-hoc geometry sensitivity with matched calibration scans."""
from extract import *
from obspy.taup import TauPyModel
from obspy.geodetics import gps2dist_azimuth,kilometers2degrees
old=np.load('data/tt_arc.npz')
starts=np.load('data/null_arc.npy')
target=604800+1140
kml=np.loadtxt('reference.csv',delimiter=',')
def ref(lat):
 assert np.min(lat)>=kml[0,1] and np.max(lat)<=kml[-1,1]
 return np.interp(lat,kml[:,1],kml[:,0])
def revised():
 m=TauPyModel('iasp91')
 pos=old['pts'];t1=[];t2=[]
 for y,x in pos:
  a=[];b=[]
  for Y,X in old['coords']:
   dist=gps2dist_azimuth(y,ref(y),Y,X)[0]/1000
   a.append(min(k.time for k in m.get_travel_times(0.,kilometers2degrees(dist),phase_list=['P','p','Pn','Pdiff'])))
   b.append(dist/1.48)
  t1.append(a);t2.append(b)
 return np.array(t1),np.array(t2)
def sweep(Z,tt,windows,phase):
 # Use the same reduction order as the public code. Process eight starts per block.
 u=np.arange(0,961,5 if phase=='P'else 30)
 t=np.rint(tt).astype(int)
 j=np.arange(t.shape[1])
 idx=t[:,None,:]+u[None,:,None]
 result=[]
 for i in range(0,len(windows),8):
  ii=windows[i:i+8,None,None,None]+idx[None]
  assert ii.min()>=0 and ii.max()<Z.shape[1]
  v=Z[j,ii]
  n=np.isfinite(v).sum(-1)
  b=np.nansum(v,axis=-1)/np.maximum(n,1)
  b[n<(4 if phase=='P'else 3)]=np.nan
  result.extend(np.nanmax(b,axis=(1,2)))
 return np.array(result)
def compute(root):
 P,T=revised()
 # Reserve +/- one full day around the March 8 clock for the target. Space eligible starts by 3 h.
 sep=np.arange(3600,15*86400-7200,10800)
 sep=sep[np.abs(sep-target)>86400]
 windows=np.r_[target,starts[:,0].astype(int),sep]
 output=dict(windows=windows,refP=P,refT=T)
 for phase,tt in [('P',P),('T',T)]:
  z=np.array([np.load(root/f'out/feat_{sta}.npz')['Z'+phase]for sta in old['stas']])
  for label,tt1 in [('original',old['tt'+phase]),('reference',tt)]:
   scores=sweep(z,tt1,windows,phase)
   print(phase,label,scores[0],len(scores),flush=True)
   output[label+phase]=scores
 np.savez_compressed('rebeam.npz',**output)
def report():
 z=np.load('rebeam.npz');arr=[]
 for mode in ('original','reference'):
  p=z[mode+'P'];t=z[mode+'T']
  if mode=='original':
   assert np.array_equal(p[1:901],starts[:,1]) and np.array_equal(t[1:901],starts[:,2])
  for tag,sl in [('cal600',slice(1,601)),('hold300',slice(601,901)),('spaced',slice(901,None))]:
   A,B=p[sl],t[sl];good=np.isfinite(A+B);A=A[good];B=B[good];n=len(A)
   P=(1+(A>=p[0]).sum())/(n+1);T=(1+(B>=t[0]).sum())/(n+1)
   mn=np.minimum((A[:,None]>=A).mean(0),(B[:,None]>=B).mean(0))
   pc=(1+sum(mn<=min(P,T)))/(n+1)
   if mode=='original'and tag=='cal600':assert abs(pc-json.load(open('data/target_result.json'))['pcomb'])<1.e-10
   q=dict(mode=mode,sample=tag,n=n,peakP=p[0],peakT=t[0],pP=P,pT=T,combined=pc)
   arr.append(q);print(*q.values())
 wr('land_scores',arr)
 print('hold overlaps',sum(np.min(abs(starts[600:,0,None]-starts[:600,0]),axis=1)<960))
if __name__=='__main__':
 if len(sys.argv)>1:compute(Path(sys.argv[1]))
 report()
