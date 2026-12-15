from pathlib import Path
import csv,collections
labels={1:'probably natural',2:'possibly natural',3:'uncertain',4:'possibly man-made',5:'probably man-made'}
records=[]
for rec in csv.DictReader(open('minchin.csv')):
 f,p=int(rec['scene']),int(rec['point'].strip('^'))
 lat,lon=rec['latitude_raw'],rec['longitude_raw']
 swap=(f,p)==(2,12)
 if swap:lat,lon=lon,lat
 assert -36<float(lat)<-34 and 90<float(lon)<92
 n=int(rec['origin'])
 records.append(dict(id=f'PHR{f}_{p:02d}',scene=f,point=p,lat=lat,lon=lon,origin=n,label=labels[n],french_flag='^' in rec['point'],table_axes_swapped=swap,table=f,page=rec['page'],pixels=rec['pixels'],area_m2=rec['area_m2'],time_utc_approx='2014-03-23T04:00:00Z'))
assert len(set(x['id'] for x in records))==len(records)==70
for f in [1,2,3,4,None]:
 a=[x for x in records if not f or x['scene']==f]
 print(f,len(a),[sum(x['origin']==n for x in a) for n in range(1,6)])
with open('objects.csv','w') as out:
 w=csv.DictWriter(out,fieldnames=records[0]);w.writeheader();w.writerows(records)
