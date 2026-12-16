from fine import *
def verify():
 rng=np.random.default_rng(47006);items=[back(q)for q in sites];s=np.arange(-1800,5400)
 z=np.array([np.interp(s,t,r).clip(0,10) for t,x,fs,a,b,r in items])
 vi=[i for i,q in enumerate(sites)if q['network'] in ('II','G')]
 N=180;Y=rng.uniform(-40,-25,N);orig=rng.uniform(1160,1480,N)
 tt=distances(Y,ref(Y))/1.48+orig
 D0=distances(lat,ref(lat))/1.48;D1=distances(fine_lat,ref(fine_lat))/1.48
 perm=np.array([rng.permutation(a)for a in tt])
 checks=[];counts=[]
 drop=rng.choice(vi,N);du=rng.uniform(-8,8,tt.shape)
 for j in range(N):
  pulses={i:packet(rng,items[i][2],1,5)[0]*5 for i in vi}
  for label,t in [('exact',tt),('jitter',tt+du),('shuffled',perm)]:
   v=z.copy()
   for i in vi:
    tm,x,fs,a,b,r=items[i];h=x.copy()
    k=round((t[i,j]-tm[0])*fs)
    h[k:k+5*fs]+=pulses[i]
    c=recursive_sta_lta(h,fs*10,fs*120)
    v[i]=np.interp(s,tm,c).clip(0,10)
   for mode in ['coarse','fine','fine_omit_one']:
    if mode=='coarse':q=beam(v,D0,1140,1500,5)
    else:
     if mode=='fine_omit_one':v[drop[j]]=z[drop[j]]
     q=scan(v,D1,1140,1500)
    # All reference null maxima are below 2.2/1.15.
    hit=q['n3']>=3 and q['peak']>2.2
    checks.append(dict(mode=mode,label=label,j=j,true_lat=Y[j],t0=orig[j],peak=q['peak'],best_lat=q['lat'],best_t=q['t'],hit=int(hit),near=int(hit and abs(Y[j]-q['lat'])<=.5 and abs(orig[j]-q['t'])<=10)))
 for label in ['exact','jitter','shuffled']:
  for mode in ['coarse','fine','fine_omit_one']:
   a=[v for v in checks if v['label']==label and v['mode']==mode]
   counts.append(dict(label=label,mode=mode,n=len(a),hits=sum(x['hit']for x in a),near=sum(x['near']for x in a)))
   print(*counts[-1].values(),flush=True)
 wr('validation_trials',checks);wr('validation',counts)
if __name__=='__main__':verify()
