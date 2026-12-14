from datetime import date,timedelta
import csv
import numpy as np
from run import SITES
from tests import coast
def run():
 obs=[r for r in csv.DictReader(open('ids.csv'))if r['x']=='110'and r['off']=='1']
 with open('split.csv','w')as a,open('exposure.csv','w')as b:
  sw=csv.writer(a);w=csv.writer(b)
  sw.writerow('case site zone season entry eligible wa exit obs_n obs_hit obs_unknown'.split())
  w.writerow('case site eligible south observed_model exit weighted_grounding weighted_max'.split())
  for case,arr in np.load('points.npz').items():
   if case.startswith('flap'):continue
   for site,z in zip(SITES,arr):
    gt,gx,gy=z[:,7:].T
    assert np.array_equal(np.isfinite(gt),(gx>=110)&(gx<=116)&(gy>=-35)&(gy<=-22))
    ok=gt<=358
    hit=coast(z)&(z[:,2]<=gt+150)
    exit=(z[:,3]==1)&(z[:,2]<=gt+150)
    late=(gt>=(date(2014,9,1)-date(2014,3,8)).days-1/72)&(gt<(date(2014,11,1)-date(2014,3,8)).days-1/72)
    regions=[('all',np.isfinite(gt),obs),('southern',gy< -28.5,[r for r in obs if float(r['lat'])< -28.5]),('northern',gy>= -28.5,[r for r in obs if float(r['lat'])>= -28.5])]
    std=np.zeros(2)
    for zone,test,sample in regions:
     for season,filt,cohort in [('all',np.isfinite(gt),sample),('sep_oct',late,[r for r in sample if r['time'][5:7] in ('09','10')])]:
      count=test&filt
      use=count&ok
      n=len(cohort)
      pos=sum(int(r['hit'])for r in cohort)
      miss=sum(int(r['unknown'])for r in cohort)
      if zone!='all' and season=='all':std+=use.sum()*np.array([pos,pos+miss])/n
      sw.writerow([case,site,zone,season,count.sum(),use.sum(),(use&hit).sum(),(use&exit).sum(),n,pos,miss])
    w.writerow([case,site,ok.sum(),sum(ok&(gy< -28.5)),sum(ok&hit),sum(ok&exit),*std.round(2)])
if __name__=='__main__':run()
