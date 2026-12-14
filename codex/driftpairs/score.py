import csv,numpy as np,math
from tests import coast
from run import SITES,N
def direction(j,k,q,cluster):
 p1,p2=j/N,k/N
 q=1-(1-q)**cluster
 if p1==p2:return 0,'undefined'
 d=math.log1p(-q*p2)-math.log1p(-q*p1)
 n=math.ceil(math.log(10)/abs(d))
 return (1 if d>0 else -1),n*cluster
def main():
 with open('outputs.csv','w')as o,open('pairs.csv','w')as p,open('reports.csv','w') as rep:
  totals=csv.writer(o);pairs=csv.writer(p);reports=csv.writer(rep)
  totals.writerow('case site day wa gate both wa_first wa_mid gate_first gate_mid exit other_dry unknown_gate unknown_reunion r50 r100 r200 early100 late100'.split())
  pairs.writerow('case day site control metric n1 n2 paired_diff_n mc_se_n lower_n upper_n'.split())
  reports.writerow('case day site control q cluster favors min_fragments_for_10'.split())
  def times(d):
   return (np.min(d),np.median(d)) if len(d) else ('','')
  for case,arr in np.load('points.npz').items():
   assert arr.shape==(len(SITES),N,10)
   for day in [180,298,365,508]:
    metrics={}
    for site,z in zip(SITES,arr):
     x,y,t,c,r,e,l,gt=z[:,:8].T
     wa=coast(z)&(t<=day)
     gate=gt<=day
     lost=(c==1)&(t<=day)
     assert ((gt<=t)|np.isinf(gt)).all()
     other=(c==2)&(t<=day)&~wa
     metrics[site]={'WA':(wa,lost),'gate':(gate,lost&~gate)}
     more=['']*6
     if day==508:
      for radius in (50,100,200):metrics[site]['R'+str(radius)]=(r<=radius,lost&(r>radius))
      more=[sum(lost&(r>100)),sum(r<=50),sum(r<=100),sum(r<=200),sum(e<=100),sum(l<=100)]
     totals.writerow([case,site,day,sum(wa),sum(gate),sum(wa&gate),*times(t[wa]),*times(gt[gate]),sum(lost),sum(other),sum(lost&~gate),*more])
    for site in ['C5','C6','C7','C8']:
     for ctrl in (['C6']if site=='C5' else [])+['SE','C4','ref','A']:
      for metric,(h1,u1) in metrics[site].items():
       h2,u2=metrics[ctrl][metric]
       diff=h1.astype(int)-h2
       s=diff.sum()
       err=round(diff.std(ddof=1)*N**.5,3)
       pairs.writerow([case,day,site,ctrl,metric,h1.sum(),h2.sum(),s,err,s-u2.sum(),s+u1.sum()])
       if metric=='WA' and not case.startswith('flap'):
        for q in [.01,.1,1]:
         for cluster in (1,10,100):
          sign,n=direction(h1.sum(),h2.sum(),q,cluster)
          reports.writerow([case,day,site,ctrl,q,cluster,ctrl if sign>0 else site if sign<0 else 'tie',n])
if __name__=='__main__':main()
