"""Exploratory test of whether early offsets are compatible with the exact final observations."""
from descent import *
def offsets(v,cut=.5):
 a=-np.inf;b=np.inf
 for r0,r1,s0,s1 in [(18400.,18380.,63.,43.),(18422.,18387.,94.,30.)]:
  d0=r0-v['b0'];d1=r1-v['b1']
  total=s0**-2+s1**-2
  chi=(d0/s0**2+d1/s1**2)/total
  a=max(a,d0-s0*cut,d1-s1*cut,chi-cut/np.sqrt(total))
  b=min(b,d0+s0*cut,d1+s1*cut,chi+cut/np.sqrt(total))
 return a,b
def run():
 a=read('earlier');r=read('adaptive');pairs=[]
 valid=[v for v in r if v['id']==433 and 90<v['sec']<110 and v['kin'] and (v['tight'] or v['warm'])]
 for w in ['R1','R2']:
  for v in valid:
   if v['w']!=w:continue
   x=next(x for x in a if x['id']==433 and x['height']==w and x['tau']==40 and x['form']=='pair')
   assert x['joint_lo_hz']<=0<=x['joint_hi_hz']
   lo,hi=offsets(v)
   lo=max(lo,x['early_late_lo_us']);hi=min(hi,x['early_late_hi_us'])
   check=[np.array([v[k]])for k in ['b0','b1','f0','f1']]
   if hi>=lo:
    for s in [lo,hi]:
     assert max(sc.scores(check[0]+s,check[1]+s,*check[2:])[:2])<=.500001
   f=sc.fits(182-check[2],-2-check[3],-6.5,6.5)
   row=dict(w=w,i=int(v['i']),steady=int(v['tight']),startup=int(v['warm']),low=lo,high=hi,overlap=int(lo<=hi),ack_lo=f[1][0],ack_hi=f[2][0],**{k:v[k]for k in ['b0','b1','f0','f1','sink0','sink1','h0','h1']})
   pairs.append(row)
 for w in ['R1','R2']:
  for k in ('steady','startup'):print(w,k,[v['i'] for v in pairs if v['w']==w and v[k]and v['overlap']])
 wr('overlap',pairs)
 joint=[]
 for i in sorted(set(v['i']for v in pairs if v['overlap'])):
  g=[v for v in pairs if v['i']==i and v['overlap']]
  if len(g)!=2:continue
  l=max(v['low'] for v in g);h=min(v['high']for v in g)
  if l>h:continue
  if all(v['steady']for v in g):a=b=c=d=0.
  else:
   a=max(v['ack_lo']for v in g);b=min(v['ack_hi']for v in g)
   c=max(182-v['f0']-6.5 for v in g);d=min(182-v['f0']+6.5 for v in g)
   a=max(a,c-6);b=min(b,d)
   if a>b or c>d:continue
  ack=(a+b)/2;req=(max(c,ack)+min(d,ack+6))/2
  for v in g:assert max(abs(v['f0']+req-182),abs(v['f1']+ack+2))<=6.50001
  joint.append(dict(i=i,flat=sc.settings()[i,0],a=sc.settings()[i,1],b=sc.settings()[i,2],low=l,high=h,req=req,ack=ack))
 print(joint);wr('shared',joint)
if __name__=='__main__':run()
