from count import *
import pymupdf
from collections import Counter
def save(n,rows):
 with open(n+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def catalog():
 groups=[];candidates=[]
 for f in ['fixed','adcp_index','glider_index','radar-total_index']:
  C=Counter()
  for i,r in enumerate(csv.reader(open('raw/'+f,errors='replace'))):
   if i<6:continue
   C['all']+=1
   try:m,M,j,J=map(float,r[2:6])
   except ValueError:
    C['bad']+=1;continue
   if not (r[6]<'2015-08'and r[7]>='2014-03'):continue
   k=r[1].split('/')[-2];v=bool(re.search('EWCT|NSCT|CSPD|CDIR|HCSP|HCDT',r[-1]))
   for nm,(w,s,e,z)in boxes.items():
    if not(m<=z and M>=s):continue
    if j>J:
     if v:C['wrap'+nm]+=1
     continue
    if j>e or J<w:continue
    C[nm]+=1
    if v:C[nm+'uv']+=1
    if v or k in ['MO','TG','HF']:
     candidates.append(dict(source=f,region=nm,kind=k,velocity=v,path=r[1],lonmin=j,lonmax=J,latmin=m,latmax=M,start=r[6],end=r[7],params=r[-1]))
  groups.append(dict(source=f,total=C['all'],bad=C['bad'],local=C['local'],local_uv=C['localuv'],control=C['control'],control_uv=C['controluv'],wrap_control=C['wrapcontrol']))
 save('catalog',groups);save('candidates',candidates)
 print(groups)
def report():
 d=pymupdf.open('raw/swac.pdf')
 x=' '.join(d[28].get_text().split())
 for z in ['21.35667°S','55.489833°E','20/01 au 26/04','07/08 au 15/09']:assert z in x
 assert 'Démerliac'in d[33].get_text()
 t=' '.join(d[34].get_text().split())
 rows=re.findall(r"(\d+) (0\.\d+) 0 (0\.\d+) (0\.\d+) vers l'Ouest",t)
 assert len(rows)==10
 save('swac_table',[dict(depth_m=a,mean_ms=b,min_ms=0,max_ms=c,std_ms=e,direction='west')for a,b,c,e in rows])
 r=pymupdf.open('raw/reg.pdf');assert 'confidentielles'in r[112].get_text() and 'RLS 503'in r[127].get_text()and 'ARTELIA'in r[128].get_text()
 # Positions only, not current QC.
 S=list(csv.DictReader(open('samples.csv')))
 assert next(int(x['window_n'])for x in S if x['file']=='new_GL_PR_AD_FNCM.nc'and x['region']=='local')==224
 assert all(int(x['window_n'])==0 for x in S if 'FNCM'not in x['file']and x['params']!='SLEV')
 assert all(int(x['window_n'])==11616 for x in S if x['params']=='SLEV')
if __name__=='__main__':catalog();report()
