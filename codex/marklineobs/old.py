from gather import *
import re,html
def old(name):
 s=(raw/name).read_text()
 return json.loads(s)['archived_snapshots'].get('closest',{}).get('url','').replace('http://web','https://web')
def links(name):
 s=(raw/name).read_text(errors='ignore')
 return [html.unescape(x)for x in re.findall(r'''href=['"]([^'"]+)['"]''',s,flags=re.I)if 'catalog' in x]
if __name__=='__main__':
 batch({'old'+str(i):old('way'+str(i)) for i in range(4)})
 for i in range(4):
  p='old'+str(i)
  if (raw/p).exists():print(p,links(p)[:9])
