from stock import *
cols=['polar500','polar','curve','linear','distance','clip']
def summary():
 rows=load('stock');data=[]
 for family in ['center','bridge']:
  for filt in ['all','pre','final4','old','oldpre']:
   z=[q for q in rows if q['mode']==family and (filt=='all'or q[filt])]
   print(family,filt,len(z),'outside',sum(q['off_min']>.0001 for q in z),'max',round(max(q['off_min']for q in z),2),'stock',np.round(np.percentile([q['stock28']for q in z],[0,100]),1))
   for k in cols:
    a=np.array([x[k]for x in z])
    x=z[a.argmax()]
    data.append(dict(mode=family,screen=filt,method=k,n=len(z),cover=int(sum(a>=0)),inside_cover=sum(q[k]>=0 and q['off_min']<.0001 for q in z),min=a.min(),max=a.max(),nearest_id=x['id'],fl=x['fl'],mach=x['mach']))
    print(k,sum(a>=0),round(a.min()),round(a.max()),x['fl'],x['mach'],end=' / ')
   print()
 wr('fuel_results',data)
if __name__=='__main__':summary()
