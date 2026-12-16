from source import *
def load(f='diagnostics'):
 return [{k:(v if k in ['mode','kind','origin']else float(v))for k,v in q.items()} for q in csv.DictReader(open(f+'.csv'))]
def groups(d):
 for m in ['center','before','after']:
  for kind in ['fixed','refit']:
   yield m,kind,[r for r in d if r['mode']==m and r['kind']==kind]
def flags(x):
 h=abs(x['bto_28a'])<=29 and abs(x['bto_28b'])<=29
 f=37000<=x['req']<=38000
 tc=x['rms26']<=60 and x['bfo_later']<=12
 c=x['call_51']<=12
 q=tc and h and c and f
 return dict(time=x['rms26']<=60,later=x['bfo_later']<=12,call=c,early=h,fuel=f,nom=x['req_early']<=37500<=x['req_late'],full=q,full_nom=q and x['req_early']<=37500<=x['req_late'],strict=q and x['call_51']<=4.3,clock=q and x['call_51']<=4.3 and x['req_early']<=37500<=x['req_late'],negative=x['min_thrust_kn']<0)
if __name__=='__main__':
 data=load()
 for m,k,z in groups(data):
  print(m,k,{y:sum(flags(x)[y] for x in z)for y in flags(z[0])})
  for field in ['rms26','bfo_later','call_51','req','req_level','bank_max','min_thrust_kn','max_thrust_kn','bto_28a','bfo_28a']:
   print(field,*np.round(np.percentile([r[field]for r in z],[0,50,100]),2),end='; ')
  print()
  print('full IDs',[int(r['id'])for r in z if flags(r)['full']])
