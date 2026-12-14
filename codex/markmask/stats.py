from track import *
from collections import Counter
def main():
 data=list(csv.DictReader(open('hidden.csv')))
 with open('summary.csv','w')as f, open('daily.csv','w')as d:
  w=csv.writer(f);w.writerow('period category n median p90 p95 max over142 over300 over1000 median_along median_lat p95lat'.split())
  out=csv.writer(d);out.writerow('period category omit n median p90'.split())
  for k in KEYS+['Dec2h','SC','A78']:
   periods={'SC':KEYS[:4],'A78':KEYS[4:6],'Dec2h':['D0','D1']}.get(k,[k])
   dp=[r for r in data if r['period']in periods]
   print(k,Counter(r['include']for r in dp))
   ctx=[r for r in dp if r['include']=='core']
   def report(label,rows):
    if not len(rows):return
    e=np.array([float(r['d_m'])for r in rows]);l=np.array([float(r['lateral_m'])for r in rows]);b=np.array([float(r['along_m'])for r in rows])
    w.writerow([k,label,len(rows),*np.quantile(e,[.5,.9,.95,1]).round(3),*(sum(e>v)for v in [142,300,1000]),round(float(np.median(b)),3),*np.quantile(l,[.5,.95]).round(3)])
    if label in ['all','slow','middle','fast','straight','nonsteady']:
     days=np.array([r['time'][:10]for r in rows])
     for j in np.unique(days):
      v=e[days!=j]
      if len(v):out.writerow([k,label,j,len(v),*np.quantile(v,[.5,.9]).round(3)])
   report('all',ctx);report('retained',[r for r in dp if r['include']!='gap'and float(r['kn'])<=20])
   for field in ['area','speed','trend','posthoc','parity']:
    for group in sorted({r[field]for r in ctx}):report(group if field in ['speed','trend']else field+group,[r for r in ctx if r[field]==group])
   for speed in ['slow','middle','fast']:
    for trend in ['straight','nonsteady','unknown']:report(speed+'_'+trend,[r for r in ctx if r['speed']==speed and r['trend']==trend])
if __name__=='__main__':main()
