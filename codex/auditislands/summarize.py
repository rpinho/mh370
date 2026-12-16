from transfer import *
from collections import Counter
def read(fn):return list(csv.DictReader(open(fn+'.csv')))
def key(r):return (r['day'],r['hour'])
def main():
 r=read('trials');noise=read('noise');print('noise',len(noise),sum(int(x['passed']) for x in noise),max(float(x['score'])for x in noise))
 print('days',Counter(x['day']for x in noise))
 assert len(r)==9*len(noise)
 out=[]
 for level in ['4.0','5.5','8.0']:
  for mode in ['hint','fixed','full']:
   for b in ['all','0','1']:
    xs=[x for x in r if x['snr']==level and x['mode']==mode and (b=='all'or x['block']==b)]
    counts=[sum(int(x[k])for x in xs)for k in ['passed','near','xyz']]
    out.append(dict(snr=level,mode=mode,block=b,n=len(xs),detected=counts[0],time_lat=counts[1],localized=counts[2]))
    if b=='all' or mode=='full':print(level,mode,b,len(xs),*counts)
  rs=[{key(x):x for x in r if x['snr']==level and x['mode']==mode}for mode in ['hint','fixed','full']]
  print('paired',sum(rs[0][k]['passed']!=rs[2][k]['passed']for k in rs[0]),sum(rs[1][k]['t']!=rs[2][k]['t']for k in rs[0]))
  assert all(float(rs[1][k]['score'])<=float(rs[2][k]['score'])for k in rs[0])
 wr('summary',out)
 if not Path('stability.csv').exists():return
 a=read('stability');x,y=[{key(i):i for i in a if i['day']!='8' and i['length']==l}for l in ('5400','8400')]
 assert x.keys()==y.keys()=={key(i)for i in noise}
 print('changed',sum((x[k]['t'],x[k]['lon'])!=(y[k]['t'],y[k]['lon'])for k in x),sum(abs(float(x[k]['t'])-float(y[k]['t']))>=70 for k in x))
 print('delta',np.quantile([abs(float(x[k]['score'])-float(y[k]['score'])) for k in x],[0,.5,.95,1]))
if __name__=='__main__':main()
