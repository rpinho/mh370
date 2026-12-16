from counts import *
def other(row):
 g=flags(row)
 for k,v in list(row.items()):
  if k.startswith('arc7_'):g[k]=g['full'] and abs(v)<=43
 g['all4']=all(g[k]for k in g if k.startswith('arc7_'))
 g['any4']=any(g[k]for k in g if k.startswith('arc7_'))
 g['intersect']=g['all4']and g['clock']
 for key in ['req_level','req_less','req_more']:
  g[key]=37000<=row[key]<=38000
 return g
def tally(label,z):
 block=dict(label=label,n=len(z))
 for k in other(z[0]):block[k]=sum(other(r)[k]for r in z)
 return block
if __name__=='__main__':
 data=load('fresh')
 assert len(data)==455
 totals=[tally(m+'_'+k,z)for m,k,z in groups(load())]
 totals.append(tally('all',data))
 totals.append(tally('selected',[q for q in data if q['earlier_pass']]))
 totals.append(tally('outside',[q for q in data if not q['earlier_pass']]))
 wr('totals',totals)
 for q in totals:print(q['label'],*[q[k]for k in ['time','later','call','fuel','early','full','strict','clock','all4','any4','intersect','req_less','req_more']])
 print('converged',sum(x['ok']for x in data))
 print('nominal and stringent',[(x['fl'],x['mach'],x['lat_at_stop'],x['call_51'],x['req'])for x in data if other(x)['intersect']])
 for name,z in [('all',data),('full',[x for x in data if flags(x)['full']]),('subset',[x for x in data if other(x)['all4']])]:
  print(name,len(z),sum(x['common_lower']<=x['common_upper']for x in z),sum(x['largest_width']<=2 for x in z))
  for k in ['early0','early1','early2','early3','early4','early5','call_51','min_thrust_kn']:
   print(k, np.round(np.percentile([x[k]for x in z],[0,50,100]),2))
