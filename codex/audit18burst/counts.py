from path import *
def read(name):
 def parse(x):
  try:return float(x)
  except ValueError:return x
 return [{k:parse(v)for k,v in r.items()}for r in csv.DictReader(open(name+'.csv'))]
def tally(rows,label,tm=60,hz=12):
 a=[q for q in rows if q['rms26']<=tm]
 b=[q for q in a if max(q['call'],q['later'])<=hz and q['bank']<=25]
 c=[q for q in b if q['peak7']<=43]
 d=dict(label=label,tm=tm,hz=hz,n=len(rows),timing=len(a),frequency=len(b),any4=sum(q['best7']<=43 for q in b),all4=len(c))
 for k in ['polar500','polar','curve','linear','distance']:
  d[k]=sum(q[k]>=0 for q in c)
  d['max_'+k]=max((q[k]for q in c),default=None)
 d['both']=sum(min(q['polar500'],q['curve'])>=0 for q in c)
 d['both_free']=sum(min(q['polar'],q['curve'])>=0 for q in c)
 return d
def run():
 totals=[]
 for tm,hz in [(60,12),(30,6)]:
  for src in ['primary','linked']:
   data=read(src)
   for kind in ('fixed','refit'):
    z=[q for q in data if q['kind']==kind]
    totals.append(tally(z,src+'_'+kind,tm,hz))
  data=read('durations')
  for k in ['all',*traces,350.,370.,380.,390.,400.]:
   totals.append(tally([q for q in data if k=='all'or q['family']==k or q['fl']==k],str(k),tm,hz))
 wr('counts',totals)
 for q in totals:
  print(*[q[k]for k in ('label','tm','n','timing','frequency','any4','all4','polar500','polar','curve','both','both_free')],*[round(q[k])if q[k]is not None else None for k in ('max_polar500','max_curve')])
if __name__=='__main__':run()
