from moorindices import *
import csv
prefix=base.split('/native/')[0]+'/native/'
u={}
for r in list(csv.reader(open('raw/fixed',errors='replace')))[6:]:
 try:a,b,c,d=map(float,r[2:6])
 except:continue
 if a<=-16 and b>=-26 and c<=62 and d>=48 and r[6]<'2015-08'and r[7]>='2014-03' and(re.search('EWCT|NSCT|CSPD|CDIR|HCSP|HCDT',r[-1])or r[1].endswith('GaletsTG_60minute.nc')):
  u['new_'+r[1].split('/')[-1]]=prefix+r[1]
if __name__=='__main__':
 for k,v in u.items():
  q=requests.head(v,timeout=15)
  print(k,q.status_code,q.headers.get('Content-Length'),flush=True)
