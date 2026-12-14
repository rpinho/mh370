from measure import *
def run():
 a=np.load('stages.npz')
 t,i,j,lon,lat,saa,m,down,up,left,right=a['meta'].T
 x=a['x'].astype(float)
 b,s,c,outer,u,v,flank=stats(x)
 v8=x[:,4:7,4:7].copy();v8[:,1,1]=-np.inf;strong=v8.max((1,2))-b
 print('all',len(c),'C2 flag-selected peaks, count 1=HGS 2=MGS 4=LGS')
 ctr=list(csv.DictReader(open('stagecounts.csv')))
 for region,z in [('southAtlantic',saa==1),('rest',saa==0)]:
  n=np.sum([[int(v[p])for p in ['centers','none','H','M','HM','L','HL','ML','HML']]for v in ctr if v['region']==region],axis=0)
  print(region,'all',n)
  match=(c>.72356668/4)&(c<.72356668*4)&(i%16>=2)&(i%16<=13)&(c<20*s)
  for key,sel in [('peaks',z),('match',z&match),('deficit',z&match&(flank<=-1.61242945*s)),('joint8',z&match&(flank<=-1.61242945*s)&(strong>=4.893611*s)),('joint',z&match&(flank<=-1.61242945*s)&(np.maximum(u,v)>=4.893611*s))]:
   print(key,sel.sum(),'stages',np.bincount(m[sel].astype(int),minlength=8),'non-HGS anywhere in cross',sum(sel&((down!=1)|(up!=1)|(left!=1)|(right!=1)|(m!=1))))
 print('examples')  
 for slot,r,col in [(348,1274,1323),(348,2856,1284),(348,2154,1323),(518,2297,1310),(1706,169,1310)]:
  q=(t==slot)&(i==r)&(j==col)
  print(slot,r,col,'n',q.sum())
  for k in np.where(q)[0]:
   print('stages',a['meta'][k,6:],'center,lower,left,right,mean flank z',np.round([c[k]/s[k],v[k]/s[k],(x[k,5,4]-b[k])/s[k],(x[k,5,6]-b[k])/s[k],flank[k]/s[k]],5))
if __name__=='__main__':run()
