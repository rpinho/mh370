from study import *
def verify():
 # Compute 30-day labels via vector operations independent of the original loop.
 meta,pos=parse()
 ends=np.array([[e['end_lon'],e['end_lat']] for e in meta])
 D=distances(np.vstack([pos[:,1:],ends]),'gshhg_high.zip')
 members={(r['site'],r['id']):r for r in csv.DictReader(open('primary_events.csv'))}
 for i,e in enumerate(meta):
  L,U=e['begin'],e['stop']; t=pos[L:U,0]
  for site in sites:
   s=shore(site);r=radius(site)
   d=D['center'if site=='Reunion100'else s][L:U]
   a=np.flatnonzero(d<=r)
   if not a.size:continue
   v=members.pop((site,e['id']))
   start=a.min();last=t[start]+720
   terminal=e['end'];actual=t[-1]
   assert v['time']==timestamp(t[start])
   escaped=np.flatnonzero((t>=t[start])&(t<=last)&(d>2*r))
   gaps=np.flatnonzero((np.diff(t)>24)&(t[:-1]>=t[start])&(t[:-1]<last))
   if gaps.size and (not escaped.size or escaped.min()>gaps.min()):want='censored_gap'
   elif escaped.size:want='escape'
   elif actual>last:want='retained'
   elif e['death'] and -18<=terminal-actual<=24 and terminal<=last:
    if e['death']==1:want='ground'if D[s][len(pos)+i]<=25 else'censored_offshore'
    else:want='retained'if actual==last else'censored_other'
   elif actual<last:want='censored_end'
   else:want='retained'
   assert v['result']==want,(v,want)
 assert not members
 print('all 889 first-episode labels reproduced by second implementation')
if __name__=='__main__':verify()
