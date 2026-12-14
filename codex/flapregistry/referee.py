import csv,re,random,datetime
from pypdf import PdfReader
from collections import Counter
def flat(t):
 return re.sub(r'\s+','',t).casefold()
def expected():
 # Reconstruct from the second PDF library's linear text, no table geometry.
 d=PdfReader('../raw/update.pdf');src={}
 for j,p in enumerate(d.pages,1):
  body=''.join(p.extract_text().split())
  for label,payload in re.findall(r'item(\d{1,2}?)(?=\d{2}[a-z]|between|october|february|july|august)(.*?)(?=item\d|$)',body,re.I):
   head,remark=payload.split('•',1)
   cat=next(s for s in ['confirmed','almost certain','highly likely','likely','not identifiable'] if flat(s) in remark.casefold())
   src[label]=(j,head,cat)
 assert set(src)==set(map(str,range(1,33))),list(src)
 report=PdfReader('../raw/report.pdf')
 for key in ['10','13','14','19']:
  page,day={'10':(205,'08 May 2016'),'13':(207,'06 June 2016'),'14':(207,'06 June 2016'),'19':(209,'21 June 2016')}[key]
  assert flat('Item No. '+key+' was found on '+day) in flat(report.pages[page-1].extract_text())
 for k in 'BCOHT':
  assert 'ae-2014-054' in flat(PdfReader('../raw/'+k+'.pdf').pages[0].extract_text())
 return src
def valid(r,src,ref):
 return r['item']==ref and src.get(r['item'])==(int(r['update_page']),''.join((r['find_label']+r['part']+r['location']).split()),r['category'])
src=expected()
records=list(csv.DictReader(open('registry.csv')))
assert len(records)==32 and len({r['item']for r in records})==32
for i,r in enumerate(records,1):
 assert valid(r,src,str(i)),(r,src[r['item']])
 assert r['first_landfall']=='unknown'
 if r['nominal_find']:
  d=datetime.date.fromisoformat(r['nominal_find'])
  assert d.strftime('%d %B %Y')==r['find_label']
  assert int(r['nominal_days'])==d.toordinal()-datetime.date(2014,3,8).toordinal()
 else: assert not r['evidence_days']
rng=random.Random(190519)
bad=0
for _ in range(4096):
 a,b=rng.sample(records,2)
 k=rng.choice([key for key in ['item','find_label','part','location','category']if a[key]!=b[key]])
 fake=dict(a);fake[k]=b[k]
 if valid(fake,src,a["item"]):bad+=1
 assert valid({**a,'part':'  '+a['part'].replace(' ',' \n ')},src,a['item'])
assert bad==0
dated=[r for r in records if r['at_least_likely']=='1'and r['nominal_find']]
assert len(dated)==20
clusters=Counter((r['location'],r['nominal_find']) for r in dated)
assert len(clusters)==17 and sorted(clusters.values())==[1]*15+[2,3]
assert len({(r['region'],r['nominal_find'])for r in dated if r['region']=='Madagascar'})==2
assert {r['item']for r in records if r['category']=='confirmed'}=={'1','10','19'}
assert {int(r['item'])for r in dated if r['drift_model_in_attribution']=='not seen in text'}=={1,2,3,4,5,6,10,16,19,22}
print('Linear text and geometric extraction agree for 32 rows. All 4096 switched fields rejected, all 4096 spacing controls accepted. 20 nominal daily likely+ rows, 17 nominal site-day groups.')

# IDs 13 and 14 are indistinguishable in the summary except their order and ID.
assert src['13']==src['14'] and not valid(records[12],src,'14')
assert not valid({**records[12],'part':records[20]['part']},src,'13')
