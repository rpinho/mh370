from level import *
def controls():
 r=np.random.default_rng(4173)
 t=r.uniform(160,1800,4096);ang=r.uniform(0,6.28,len(t))
 e=np.c_[np.sin(ang),np.cos(ang)]
 c=r.uniform(-1,1,(len(t),2))
 a=c-e*(t%1)[:,None];b=a+e
 d=a-c;v=b-a
 sec=np.floor(t)+np.clip(-np.sum(d*v,1)/np.sum(v*v,1),0,1)
 assert max(abs(sec-t))<1e-8 and ((abs(np.roll(sec,1)-t)<1e-5)).sum()==0
 slope=r.uniform(52,60,len(t));gap=slope*lag
 h=constants('spline',500);p=np.zeros_like(e)
 lo,hi=envelope(np.c_[p,slope],np.c_[p,-slope],h)
 assert (hi>=184).all()
 assert (envelope(np.c_[p,-slope],np.c_[p,slope],h)[1]<0).all()
 print('4096 clocks, injected changes, reversed and displaced controls')
def origins(k,p):
 centers={'nom':[532.856,503.718],'tight':[532.16,502.91],'aff':[528.72,496.11],'free4':[534.79,490.77]}
 for key,c in centers.items():
  b=np.loadtxt(key+'.csv',delimiter=',')[k-1];x,y=((p[:,:2]-p[-1,:2])/[1852,-1852]).T
  q=np.column_stack([b[0]+b[2]*x-b[3]*y,b[1]+b[3]*x+b[2]*y])
  if len(b)>4:q[:,1]+=b[4]*x+b[5]*y
  v=np.diff(q,axis=0);w=q[:-1]-c
  f=np.clip(-np.sum(w*v,axis=1)/np.sum(v*v,axis=1),0,1)
  d=norm(w+f[:,None]*v)
  j=d.argmin()
  if key=='nom':
   assert abs(j+f[j]-np.loadtxt('clock.csv',delimiter=',',skiprows=1)[k-1,1])<.01
  yield key,j+f[j]-120
  good=np.flatnonzero(d<=40)
  if len(good):
   for seg in np.split(good,np.flatnonzero(np.diff(good)>1)+1):
    if j not in seg:
     ii=seg[d[seg].argmin()];yield key+'alt',ii+f[ii]-120
def run():
 controls();rows=[]
 for k,p in dataset():
  clocks=list(origins(k,p));print('origins',k,[(s,round(float(t),1))for s,t in clocks])
  for m in ['w1','w2','w4','cubic','pchip']:
   a,b,v,u=cells(p,m,lag)
   for ep in ['spline','linear']:
    c=constants(ep,500)
    h=envelope(v-u,u,c)[1].max(1);l=lower(u,ep).min(1)
    for rounding in ([0,1]if m.startswith('w')else [0]):
     w=int(m[1])if rounding else 1
     drop=h+rounding*((2*c['hi']+c['dz'])*.3048+(2*c['hor']+c['dh'])*4*np.sqrt(2))/w
     floor2=l-rounding*(c['hor']*4*np.sqrt(2)+(c['hi']+c['dz'])*.3048)/w
     for fit,t in clocks:
      out=dict(case=k,method=m,ephem=ep,rounded=rounding,fit=fit,origin=round(t,5))
      A=a-t-lag;B=b-t+lag
      for low,high in [(90,150),(60,180),(0,240),(220,220)]:
       ok=(A<=high)&(B>=low)
       out['hz'+str(high)]=round(drop[ok].max(initial=-9999),5)
       out['lev'+str(high)]=round(floor2[ok].min(initial=9999),5)
       out['both'+str(high)]=int(np.any(ok&(drop>=132)&(floor2<=26)))
      for need,maximum in [(132,26),(152,11),(184,-2)]:
       ok=(drop>=need)&(B>=0)
       out['delay'+str(need)]=round(A[ok].min(initial=9999),5)
       out['paired'+str(need)]=round(A[ok&(floor2<=maximum)].min(initial=9999),5)
      rows.append(out)
 save('all',rows)
 for kind in ['nom','common','all']:
  r=[q for q in rows if kind=='all'or(kind=='common'and not q['fit'].endswith('alt'))or q['fit']=='nom']
  print(kind,len(r))
  for h in (150,180,220,240):
   q=max(r,key=lambda q:q['hz'+str(h)])
   print(h,q['case'],q['fit'],q['method'],q['hz'+str(h)],min(a['lev'+str(h)]for a in r),sorted({a['case'] for a in r if a['both'+str(h)]}))
  for limit in [132,152,184]:
   for prefix in ['delay','paired']:
    key=prefix+str(limit);q=min(r,key=lambda t:t[key]);print(key,q['case'],q['fit'],q['method'],q[key])
if __name__=='__main__':run()
