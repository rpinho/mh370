from pathlib import Path
import hashlib,json,gzip,re,csv
from fetch import root,urls
from more import urls2
from final_fetch import urls3
from search import u
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build():
 with open('sources.csv','w')as f:
  w=csv.writer(f);w.writerow(['key','url','fetch','bytes','sha256'])
  for k,v in {**urls,**urls2,**urls3,**u}.items():
   p=root/k;log=(root/(k+'.log')).read_text()
   w.writerow([k,v,log[:log.find('curl:')].strip(),p.stat().st_size if p.exists()else '',digest(p)if p.exists()else ''])
 for key in ['nci1','nci2','csw2','phase1source','optimal','item923','cloudold.log','cloudnew.log']:
  data=(root/key).read_bytes()
  Path(key+'.gz').write_bytes(gzip.compress(data,mtime=0))
 names={a['title'] for f in ['arc','arc4']for a in json.load(open(root/f))['results']}
 ag={a['title'] for f in ['Aust1','Au100','Au200','Au300']for a in json.load(open(root/f))['result']['results']}
 Path('catalogues.json').write_text(json.dumps(dict(arc=sorted(names),au=sorted(ag)),indent=1)+'\n')
if __name__=='__main__':build()
