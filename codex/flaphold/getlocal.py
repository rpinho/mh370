from fetch import *
from selectgdp import read
base='https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude,drogue_lost_date,typedeath,DrogueCenterDepth,typebuoy,WMO,deploy_date'
def get(f,url):
 p=Path(f)
 if not p.exists():
  tmp=p.with_suffix('.temp')
  subprocess.run(['curl','--http1.1','-fsS','--retry','2','--max-time','150','--compressed',url,'-o',str(tmp)],check=True)
  assert tmp.read_bytes().startswith(b'ID,time')
  tmp.rename(p)
 print(p,p.stat().st_size,flush=True)
 return [str(p),hashlib.sha256(p.read_bytes()).hexdigest(),url]
def first():
 rows={}
 for q in read('local.csv')[1:]:
  if not '1970-01-01T00:00:00Z'<q['deploy_date']<=q['drogue_lost_date']<=q['time']:continue
  if q['ID']not in rows or q['time']<rows[q['ID']]['time']:rows[q['ID']]=q
 return rows
if __name__=='__main__':
 a=get('local.csv',base+'&time%3E=2014-03-08T00:00:00Z&time%3C=2015-06-29T18:00:00Z&latitude%3E=-42&latitude%3C=-28&longitude%3E=80&longitude%3C=105')
 ids=sorted(first())
 print(len(ids),ids[:3],flush=True)
 b=get('localplus.csv',base+'&time%3E=2014-03-08T00:00:00Z&time%3C=2015-07-29T18:00:00Z&ID=~%22'+'%7C'.join(ids)+'%22')
 with open('localsources.csv','w')as f:
  w=csv.writer(f);w.writerow(['file','sha256','url']);w.writerows([a,b])
