from pathlib import Path
from datetime import date,datetime
from collections import Counter,defaultdict
from bs4 import BeautifulSoup
import csv,re,pymupdf as pdf
root=Path('../raw')
def text(t):return ' '.join(t.split())
def doc(k):return pdf.open(root/(k+'.pdf'))
def status(t):
 t=t.lower().replace('ldentifiable','identifiable')
 return next(s for s in ('almost certain','highly likely','confirmed','not identifiable','likely','under evaluation') if s in t)
def extract(k):
 d=doc(k)
 out={}
 for p in (d[185:199] if k=='report' else d):
  table=p.find_tables()[0].extract()
  for row in table:
   row=[text(x) for x in row if x]
   if not row[0].startswith('Item'):continue
   ref,when,part,where,remarks=row
   n=int(ref.split()[1]);assert n not in out and n==len(out)+1
   out[n]=(when,part,where,status(remarks),p.number+1,remarks)
 return out
def write(k,rows):
 with open(k+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def plaintext(k):
 return [text(pg.get_text()) for pg in doc(k)]
versions=['old16','feb17','old17','report','update']
history={v:extract(v) for v in versions}
assert [len(x)for x in history.values()]==[22,27,27,27,32]
for file in ['index','archive']:
 links=BeautifulSoup((root/(file+'.html')).read_bytes(),'html.parser')
 names=sorted(a.get_text(strip=True).split(' - ')[-1]for a in links.find_all('a')if 'Summary of Debris Recovered' in a.get_text(strip=True))
 assert len(names)==4,names
summary=text(doc('report')[437].get_text()).split('Ref. Debris Status')[-1].split('Table 2.6A')[0]
pairs=re.findall(r'Item (\d+) (.*?)(?= Item \d+ |$)',summary)
assert len(pairs)==27
for num,field in pairs:
 i=int(num)
 assert history['report'][i][3]==status(field)==history['update'][i][3],(i,field)
app='A B B C C D E F G H I J K L G M M N O P Q R S T U V W'.split()
atsb={2:1,3:2,4:3,5:4,19:5,10:6}
for k,u in [('B',1),('C',2),('O',3),('T',4),('H',5)]:
 assert f'update No. {u}'in plaintext(k)[0]
assert 'taken on 23 December 2015'in plaintext('C')[2] and 'Photograph taken 23 Dec 2015'in plaintext('C')[4]
assert 'around 10 May 2016'in plaintext('H')[2] and '404'in plaintext('H')[2]and'404'in plaintext('mauritius')[0]
assert 'On 20 June 2016'in plaintext('O')[2]and 'Pemba'in plaintext('O')[2]
assert 'Two items' in plaintext('T')[2] and 'reportedly washed ashore in February 2016'in plaintext('T')[2]
assert '29/07/2015'in plaintext('A-2')[3]
def norm(x):return re.sub(r'[^a-z0-9]','',x.lower().replace('stabiliser','stabilizer'))
registry=[];changes=[];circular=[]
prose=plaintext('report')
other={10:'08 May 2016',13:'06 June 2016',14:'06 June 2016',19:'21 June 2016'}
assert 'rear, moveable section' in prose[212] and 'fixed, forward portion' in prose[212]
for i,(day,part,place,grade,page,_) in history['update'].items():
 dates={};statuses={}
 for k,h in history.items():
  if i not in h:continue
  dates[k]=h[i][0];statuses[k]=h[i][3]
  changes.append(dict(item=i,version=k,date=h[i][0],part=h[i][1],location=h[i][2],category=h[i][3],page=h[i][4]))
 assert all(d==day for d in dates.values()),(i,dates)
 if i<=27:
  a=app[i-1]
  rd,rp,rl,rg,pg,rm=history['report'][i]
  assert norm(rp)==norm(part) and (i==1 or norm(rl)==norm(place)),(i,rp,part,rl,place)
  assert f'1.12{a}'in rm,(i,rm)
  files=['A-1','A-2']if i==1 else [a]
  pages=[(k,j+1)for k in files for j,t in enumerate(plaintext(k))if 'drift path model'in t.lower()]
  if pages:circular.append(i)
  model='cited'if pages else 'not seen in text'
  if i in [6,7,8,9,11,12,15,16,18,20,22,26,27]:assert day in ' '.join(plaintext(a)),(i,day)
 else:
  files=[];model='not assessed';pages=[]
 when='';resolution='broad interval'if 'Between' in day else 'month'
 if re.match(r'\d+ ',day):
  when=datetime.strptime(day,'%d %B %Y').date()
  resolution='around day' if i==10 else 'day'
 if i<=27:
  pattern=rf'Item (?:No\. )?{i}\b.*?{other.get(i,day)}'
  loc=[j for j in range(200,213)if re.search(pattern,prose[j-1])]
  assert len(loc)==1,(i,loc)
 else:loc=['']
 if i in other:resolution='conflicting days'
 prec=date(2015,12,23) if i==4 else min(datetime.strptime(other[i],'%d %B %Y').date(),when) if i in other else when
 if i==24:resolution='reported wash-up month'
 event={4:'earlier beach photograph',10:'earlier find in narrative, ATSB timing approximate',13:'earlier find in narrative',14:'earlier find in narrative',19:'earlier find in table and ATSB report',24:'reported wash-up, not identified'}.get(i,'catalogue find')
 region=next(r for r in ['Rodrigues','Mauritius','Madagascar','Tanzania','Mozambique','South Africa','Réunion'] if r in place)
 age=lambda dt:(dt-date(2014,3,8)).days if dt else ''
 registry.append(dict(item=i,category=grade,at_least_likely=int(grade!='not identifiable'),part=part,location=place,region=region,find_label=day,precision=resolution,nominal_find=when,nominal_days=age(when),earliest_documented_day_if_daily=prec,evidence_days=age(prec),evidence_type=event,narrative_label=other.get(i,day if i<=27 else ''),narrative_pdf_page=loc[0],first_landfall='unknown',drift_model_in_attribution=model,drift_pages=' '.join(f'{k}:{j}'for k,j in pages),atsb_part=atsb.get(i,''),appendix=' '.join('1.12'+k for k in files),update_page=page))
assert circular==[7,8,9,11,12,15,18,20,26,27],circular
write('registry',registry);write('versions',changes)
for k,h in history.items():print(k,Counter(r[3]for r in h.values()))
for r in registry:
 if r['at_least_likely']:print(r['item'],r['region'],r['nominal_days'],r['evidence_days'])
