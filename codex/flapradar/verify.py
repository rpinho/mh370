from prepare import *
from score import qc,a,g,groups,loss,scores
import h5py,json
from scipy.spatial.distance import cdist
from scipy.special import ndtr
def check():
 s=np.genfromtxt('smos.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
 assert len(s)==1256
 for k in np.unique(s['k']):
  v=s[s['k']==k]
  assert np.all(np.floor(v['h']/24)==int(k[1:3])-67)
  u=v[np.argmin(v['FD'])]
  print(k,len(v),'nearest FD km, hour, obs, sigma, H B',np.round([u[t] for t in ('FD','h','obs','sig','h50','b50')],5))
 print('before modeled release',np.count_nonzero(s['h']<1/3))
 assert len(a)==273
 for p in ('FD','H','B'):
  d=a[qc(3072)]
  print('Aquarius paired nearest',p,np.round(d[p].min(),3))
  v=s[s[p]<=200]
  for h in [0,1/3]:
   out=[]
   for k in np.unique(v['k']):
    z=v[(v['k']==k)&(v['h']>=h)]
    if len(z)<8: continue
    z=z[np.argsort(z['y'])]
    ptp=np.ptp(z['y'])*111
    if ptp<100:continue
    # local plane fit with x and y, project north slope and uncertainty
    x=(z['x']-92.25)*90.7;y=(z['y']+35.555)*111
    A=np.stack((x,y,np.ones_like(y)),axis=1)
    w=np.linalg.pinv(A)[1]*100
    X=np.c_[x,y];D=cdist(X,X)
    w1=w*z['sig']
    sd=np.sqrt(w1@np.exp(-D/50)@w1)
    out.append([*(w@z[c] for c in ('obs','h50','b50')),sd,loss(z['obs'],z['h50']),loss(z['obs'],z['b50'])])
   o,H,B,sd,Hs,Bs=np.array(out).T
   print('slope per 100 km',p,h,len(o),'median observed H B sigma, max model separation/sigma, fit',np.round([*np.median([o,H,B,sd],axis=1),max(abs(H-B)/sd),np.sqrt(Hs.mean()),np.sqrt(Bs.mean())],5))
 print('last 2 matched SMOS times H B differences observed vs models')
 for k in ['A721','D721']:
  z=s[s['k']==k];x,y=(z[c] for c in ('x','y'))
  for radius in [50,100]:
   h=(z['H']<=radius);b=(z['B']<=radius)
   w=h/h.sum()-b/b.sum()
   D=cdist(np.c_[x*91,y*111],np.c_[x*91,y*111])
   sd=np.sqrt((w*z['sig'])@np.exp(-D/50)@(w*z['sig']))
   print(k,radius,h.sum(),b.sum(),(h&b).sum(),np.round([*(w@z[c] for c in ['obs','cap','h50','b50']),sd],5))
 # Recompute geo distances by sphere, check samples and AOI coverage
 for v in [s,a]:
  x,y=np.deg2rad(v['x']-92.24959),np.deg2rad(v['y']+35.555046)
  D=12742*np.arcsin(np.sqrt(np.sin(y/2)**2+np.cos(np.deg2rad(v['y']))*np.cos(np.deg2rad(35.555046))*np.sin(x/2)**2))
  print('distance disagreement max',np.round(max(abs(D-v['FD'])),4))
  assert max(abs(D-v['FD']))<.8
  def xyz(x,y):
   y=np.deg2rad(y);x=np.deg2rad(x)
   e=6.69437999014e-3
   N=6378.137/np.sqrt(1-e*np.sin(y)**2)
   return np.array([N*np.cos(x)*np.cos(y),N*np.sin(x)*np.cos(y),(1-e)*N*np.sin(y)])
  chord=np.linalg.norm(xyz(v['x'],v['y'])-xyz(92.24959,-35.555046)[:,None],axis=0)
  arc=12742*np.arcsin(chord/12742)
  print('ellipsoid chord arc check max km',round(max(abs(arc-v['FD'])),7))
  assert max(abs(arc-v['FD']))<.001
 # scalar trilinear comparison against all footprint centers
 for k in 'hb':
  t,y,x,f=grid(k)
  for v in [s,a]:
   vals=[]
   for row in v:
    i,j,l=[np.searchsorted(r,row[c]) for r,c in zip([t,y,x],['h','y','x'])]
    vals.append(np.interp(row['h'],t[i-1:i+1],[np.interp(row['y'],y[j-1:j+1],[np.interp(row['x'],x[l-1:l+1],f[ii,jj,l-1:l+1]) for jj in [j-1,j]]) for ii in [i-1,i]]))
   assert max(abs(v[k+'0']-vals))<1e-10
   print('trilinear match',k,len(vals))
 z=groups('FD',200,3072)
 assert sum(len(d) for q in z.values() for d in q)==187
 assert np.allclose(np.sqrt(scores(z,120).mean(0)),[.16246,.16046,.2372,.23438],atol=6e-6)
if __name__=='__main__':check()
