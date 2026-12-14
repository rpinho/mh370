import json,hashlib,random,re,sys,zlib,struct,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from remotezip import entries
from nested import inner
from old import links

raw=Path('raw')
def js(k):return json.loads((raw/k).read_text())
def mission(name):return bool(re.search(r'(?<![a-z0-9])m(?:ission)?[-_ ]?0*167(?![a-z0-9])',name,re.I))
def broad(name):return bool(re.search(r'167|(?:20)?17[-_]?01[-_]?(?:09|1[012])',name,re.I))
def qualify(s):
 return mission(s) and bool(re.search(r'(?<![a-z0-9])auv(?![a-z0-9])',s,re.I)) and bool(re.search(r'(?<![a-z0-9])(?:nav|navigation|usbl|acceptance|swath)(?![a-z0-9])',s,re.I))
def controls(seed):
 r=random.Random(seed)
 for j in range(1000):
  ident=r.choice(['M','Mission','mission','m'])+r.choice(['','-','_',' '])+r.choice(['','0','00'])+'167'
  label=r.choice(['AUV','auv'])+'_'+ident+'_'+r.choice(['nav','navigation','USBL','acceptance','swath'])+'.txt'
  assert qualify(label) and broad(label)
  neg=label.replace(ident,ident+r.choice(list('0139xyz')))
  assert not qualify(neg)
  assert not qualify('Vessel'+label[3:])
  num=str(r.choice([x for x in range(140,195) if x!=167]))
  assert not qualify(label.replace('167',num))
  assert not qualify(r.choice(['AUV_Mission167_5m_cog.tif','AUV_M0167_SSS.tif','USBL_20170112_vessel.txt','navigation/M167_Vessel.shp']))
 return (1000,4000)
def coverages(name):
 root=ET.parse(raw/name)
 tag='Layer' if name=='wms' else 'FeatureType'
 t=[x.findtext('{*}Name','') for x in root.iterfind('.//{*}'+tag) if 'MH370' in x.findtext('{*}Name','')]
 # Regression for default namespace in WFS
 assert len(t)==5 and sorted(t)==sorted(re.findall(r'<(?:\w+:)?Name>([^<>]*MH370[^<>]+)</(?:\w+:)?Name>',(raw/name).read_text()))
 return sorted(t)
def directory(data):
 # independent central directory decoder
 assert data[-22:-18]==b'PK\5\6'
 n,size=struct.unpack_from('<HI',data,len(data)-12)
 i=len(data)-(98 if data[-42:-38]==b'PK\6\7' else 22)-size
 names=[]
 for _ in range(n):
  assert data[i:i+4]==b'PK\1\2'
  a,b,c=struct.unpack_from('<HHH',data,i+28)
  names.append(data[i+46:i+46+a].decode())
  i+=46+a+b+c
 return names
def main(gp):
 with ThreadPoolExecutor(3) as e:checks=list(e.map(controls,[11,29,311]))
 print('injections',sum(n for n,m in checks),'rejects',sum(m for n,m in checks))
 for f in sorted(raw.glob('*.status')):
  s=js(f.name)
  if f.with_suffix('').exists():
   data=f.with_suffix('').read_bytes()
   assert s['sha256']==hashlib.sha256(data).hexdigest() and s['n']==len(data)
 for n in ['start','end','auvend']:
  s=js(n+'.status')
  assert s['code']==206 and s['contentRange']==s['headers']['Range'].replace('=',' ')+'/'+js('ZIP.status')['size']
  assert s['modified']==js('ZIP.status')['modified']
 d=js('doiraw')['data']
 assert d['id']=='10.4225/25/5b0cd2b84a2dc' and d['attributes']['url'].endswith('120962')
 x=' '.join(' '.join(ET.parse(raw/'ncirec0').getroot().itertext()).split())
 assert 'RETIRED:' in x and 'decommissioned in April 2025' in x and 'available upon request' in x and d['id'] in x
 v=ET.parse(raw/'ncixml')
 assert 'MH370' in v.getroot().attrib['name']
 assert sum(len(v.findall('.//{*}'+n)) for n in ('dataset','catalogRef'))==0
 print('NCI retired April 2025. Live iy57 index has no dataset or catalogRef.')
 keys=['wayroot','nav','gis','old0','old1','old2','old3','dli','rdi']
 folders={k:sorted(x.split('/')[0]for x in links(k) if re.fullmatch('[A-Za-z0-9_-]+/catalog.html',x))for k in keys}
 assert folders['gis']==['contacts','coverage','data_holidays','tracklines'] and len(folders['nav'])==6
 assert not any(broad(x) for k in keys for x in links(k))
 assert '432.2 Mbytes' in (raw/'dli').read_text() and js('dl.status')['code']==429
 print('Archive root folders',len(folders['wayroot']),'GIS',','.join(folders['gis']),'nav groups',len(folders['nav']),'manifest 432.2 MB listing only')
 assert coverages('wfs')==coverages('wms')
 print('Layer titles matching MH370 in both WFS and WMS',len(coverages('wfs')))
 for t in ['ACQUISITIONS','COMPILATIONS']:
  j=js('all'+t); rows=[f['properties']for f in j['features']]
  assert len(rows)==int(j['numberMatched'])
  filtered=[r for r in rows if re.search(r'MH[\s-]?370|GP[\s-]?1500|120962|iy57|southern indian|search phase [2T]',json.dumps(r),re.I)]
  direct=js('reg'+t)
  assert sorted(str(r)for r in filtered)==sorted(str(f['properties'])for f in direct['features'])
  assert not any(mission(json.dumps(r)) for r in rows)
  assert not any(broad(json.dumps(r))for r in filtered)
  print(t,'rows',len(rows),'related',len(filtered),'target mission tokens 0')
  if t=='COMPILATIONS':
   phase=[r for r in filtered if 'Phase 2' in r['NAME']]
   assert len(phase)==4 and all(r['DATA_URL']==js('ZIP.status')['url']and '5m' in r['NAME'] for r in phase)
   assert sum('Autonomous' in r['NAME'] for r in phase)==1
 z=entries(); assert directory((raw/'end').read_bytes())==[p[0]for p in z]
 assert len(z)==4 and z[0][2:]==(714459352,714618713)
 i,y,w=inner()
 assert w.namelist()==directory(y) and len(w.namelist())==2
 assert w.read('metadata.txt')==b'http://pid.geoscience.gov.au/dataset/ga/120969'
 b=(raw/'start').read_bytes()
 for name in [z[0][0],w.namelist()[0]]:
  hdr=struct.unpack_from('<4s5H3I2H',b)
  assert hdr[0]==b'PK\x03\x04' and hdr[3]==8 and b[30:30+hdr[-2]].decode()==name
  b=zlib.decompressobj(-15).decompress(b[30+sum(hdr[-2:]):],1000000)
 assert b[:4]==b'II+\0' and b'GDAL_STRUCTURAL_METADATA' in b
 print('AUV archive',z[0][3],'uncompressed bytes. Inner directory',w.namelist(),'metadata',w.read('metadata.txt').decode(),'recovered DEFLATE block offset',i)
 assert hashlib.file_digest(gp.open('rb'),'sha256').hexdigest()==Path('GP.sha256').read_text().split()[0]
 with zipfile.ZipFile(gp) as c:
  assert gp.stat().st_size==z[3][3] and len(c.namelist())==2 and c.read('metadata.txt')==w.read('metadata.txt')
  assert sum(s.endswith('cog.tif') for s in c.namelist())==1
 print('Cached control also has only one COG and the identical metadata URL.')
if __name__=='__main__':main(Path(sys.argv[1]))
