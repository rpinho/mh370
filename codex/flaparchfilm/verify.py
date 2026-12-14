import csv,json,re,hashlib,random
from pathlib import Path
def classify(z):
 s=z.get('status')
 if s is None:return 'network_error'
 if s!=200:return 'HTTP_'+str(s)
 p=Path('raw')/z['name'];b=p.read_bytes()
 if b[4:8]==b'ftyp':return 'candidate_binary_video'
 if b.startswith((b'\x89PNG',b'GIF8',b'\xff\xd8\xff')):return 'candidate_image'
 if b'Index of /~griffin/MH370/fieldwork' in b:return 'root_listing'
 if b'within.website' in b:return 'challenge'
 if b'client timeout' in b:return 'api_timeout'
 if b.startswith(b'[["urlkey"'):return 'cdx_metadata'
 if b.startswith(b'{"serviceName"'):return 'archive_index'
 return 'other'
def verify():
 out=[]
 for q in sorted(Path('raw').glob('*.json')):
  z=json.loads(q.read_text())
  if 'bytes'in z:
   p=q.with_suffix('');data=p.read_bytes()
   assert len(data)==z['bytes'] and hashlib.sha256(data).hexdigest()==z['sha256']
  out.append([z['name'],classify(z),z['requested'],z.get('error','')])
 assert all('candidate'not in q[1]for q in out)
 d=json.load(open('raw/cdx'));rows=[dict(zip(d[0],r))for r in d[1:]]
 for r in rows:assert r['statuscode']=='200'
 assert len(rows)==2 and rows[1]['original'].endswith('February08/d12p2map1.mp4')
 assert rows[0]['timestamp']=='20211129020943'
 assert json.load(open('raw/index2021.json'))['headers']['memento-datetime']=='Mon, 29 Nov 2021 02:09:43 GMT'
 folders=re.findall('href="([A-Z][A-Za-z0-9]+/)"',Path('raw/index2021').read_text())
 assert 'February07/'in folders and 'February08/'in folders and 'March23/'in folders
 assert 'February23/'not in folders
 assert json.load(open('raw/pt'))['response_items']==[]
 with open('availability.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['name','result','source','error']);w.writerows(out)
 print('checked requests',len(out),'root folders',folders,'CDX',len(rows),'distinct new movies',0)
if __name__=='__main__':verify()
