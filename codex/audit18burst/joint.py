"""Additional cross-check using exact handshakes, both full calls, and a single offset. No refitting of flight commands."""
from decay import *
def clock(s):
 h,m,v=map(float,s.split(':'));return h*3600+m*60+v
def joint():
 c=read('calls');tm=np.array([clock(q['utc'])for q in c])
 assert len(c)==80 and np.where(np.diff(tm)==0)[0].tolist()==[16]and c[16]['channel']!=c[17]['channel']
 hand=68400.+np.array([2462.906,6064.904,9686.905,13281.906,18659.928])
 events=np.r_[hand,tm]
 freq_obs=np.r_[111.,141.,168.,204.,252.,[x['hz']for x in c]]
 results=[];details=[]
 for kind,q,p in cases():
  u={'ts':events}
  for k in ('lat','lon','h','ve','vn','vz'):u[k]=np.interp(events,p['ts'],p[k])
  for name in ['native','R1','R2']:
   tag=dict(kind=kind,id=int(q['id']),height=name)
   z=p if name=='native' else corrected(p,name,.1)
   v={k:np.interp(events,z['ts'],z[k])for k in u}
   radio=np.array([independent(v,k)for k in range(len(events))])
   late=radio[:,0][:5]-t.BTO_ARC_OBS_US[1:6];y=radio[:,1]-freq_obs
   for j,s in enumerate(events):
    details.append(dict(**tag,index=j,seconds=s,channel='R1200' if j<5 else c[j-5]['channel'],hz=y[j],us=late[j] if j<5 else ''))
   df=freq(z,etime)-ef;early=timing(z,etime)-et
   lo=max(np.nanmax(-immediate.e.width-early),-58-min(late));hi=min(np.nanmin(immediate.e.width-early),58-max(late))
   sel=[2,3,4,5,7];d=etime[sel]-etime[1]
   for form in ['pair','means','all']:
    g={'pair':y[[5,-1]],'means':np.array([y[5:56].mean(),y[56:].mean()]),'all':y[5:]}[form]
    yy=np.r_[y[:5],g];lower=-7-min(yy);upper=7-max(yy)
    for tau in [40.,54.2,70.]:
     # A common bias changes both the amplitude inferred from the ack and each steady prediction.
     f=np.exp(-d/tau);base=df[sel]-df[1]*f
     L=max(lower,max((-7-base)/(1-f)));H=min(upper,min((7-base)/(1-f)))
     if L<=H:
      b=(L+H)/2
      assert max(abs(np.r_[yy+b,df[sel]+b-(df[1]+b)*f]))<=7.000001
     results.append(dict(**tag,form=form,tau=tau,early_late_lo_us=lo,early_late_hi_us=hi,peak_us=max(abs(late)),peak_r_hz=max(abs(y[:5])),peak_c_hz=max(abs(g)),late_lo_hz=lower,late_hi_hz=upper,joint_lo_hz=L,joint_hi_hz=H,timing=int(lo<=hi),frequency=int(L<=H)))
 wr('joint',results);wr('late',details)
 for q in results:
  if q['height']=='R1'and q['tau']==54.2:
   print(q['id'],q['form'],*np.round(list(q.values())[5:],2))
 assert len(results)==162 and len(details)==1530
if __name__=='__main__':joint()
