from report import *
def verify():
 z=load('bridge');verify=[];warm=[]
 for x in z:
  if not flags(x)['full']:continue
  j=int(x['id'])
  a,b,ok=bfit(grid[j],1.);assert ok
  q=evaluate(j,a,b,.5)
  verify.append(dict(id=j,delta_turn=q['turn']-x['turn'],delta_rms=q['rms26']-x['rms26'],delta_call=q['call_51']-x['call_51'],delta_need=q['req']-x['req'],delta7=max(abs(q[k]-x[k])for k in q if k.startswith('arc7_')),same=all(other(x)[k]==other(q)[k] for k in ['full','all4','intersect']),join_m=q['proxy_error_m']))
  tt=np.array([q[f't{i}']for i in range(8)])
  ff=np.array([q[f'f{i}']for i in range(8)])
  pick=[2,3,4,5,7]
  lo=np.max((-tt-e.width)[e.R]);hi=np.min((-tt+e.width)[e.R])
  for tau in [40.,54.2,70.]:
   c=ff-ff[1]*np.exp(-(e.clock-e.clock[1])/tau)
   warm.append(dict(id=j,tau=tau,lower=lo,upper=hi,request=ff[0],ack=ff[1],standard_raw_max=max(abs(ff[pick])),standard_warm_max=max(abs(c[pick])),**{'adjusted'+str(i):c[i]for i in pick}))
 print('checks',len(verify),sum(r['same']for r in verify))
 print('max',*[max(abs(x[k])for x in verify) for k in verify[0]])
 print('warm',*[warm[i]for i in range(3)],sep='\n')
 wr('linkcheck',verify);wr('warm',warm)
if __name__=='__main__':verify()
