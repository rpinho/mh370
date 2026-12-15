from prepare import *
import json,collections,shapely as sh
def read(k):return json.loads((raw/k).read_text())
a=read('cdfullmore')
assert len(a['value'])==a['@odata.count']==len(set(i['Id'] for i in a['value']))
b=read('cdallmore')
assert len(b['value'])==b['@odata.count']
assert read('cdccmmore')['@odata.count']==0
print('global CCM',len(a['value']),'local all',len(b['value']),'local CCM',0)
print('local asf',len(read('asf')['features']),'March 2020',len(read('asfpos')['features']))
assert sum('SAR' in i['Name'] for i in b['value'])==0
for p in ['RS02','CS00','TX01']:
 records=[i for i in a['value'] if i['Name'].startswith(p+'_SAR')]
 polys=[sh.from_wkt(i['Footprint'].split(';',1)[1][:-1]) for i in records]
 print(p,len(records),'intersections',sum(q.intersects(sh.box(89,-38,95,-32)) for q in polys),'lat range',min(q.bounds[1] for q in polys),max(q.bounds[-1] for q in polys))
 print('example',records[0]['Name'],records[0]['Footprint'][:80])
 assert not any(q.intersects(sh.box(89,-38,95,-32)) for q in polys)
smos=[i for i in b['value'] if 'MIR_OSUDP2' in i['Name']]
print('SMOS L2',len(smos));print(smos[0]['Name'],smos[0]['ContentLength'])
for i in sorted(raw.glob('*.record')):
 r=json.loads(i.read_text())
 if r.get('code')!=200:print(i.stem,r.get('code',r.get('error','')[:50]))
prev=read('overlap')
assert len(prev['value'])==prev['@odata.count']
z=[d for d in prev['value'] if '_SAR_' in d['Name'] and d['ContentDate']['End']>='2014-03-08T00:00:00']
print('March 7 check',len(prev['value']),'radar touching midnight',len(z))
assert all(not sh.from_wkt(q['Footprint'].split(';',1)[1][:-1]).intersects(sh.box(89,-38,95,-32)) for q in z)
print('broad end filter',read('boundary')['@odata.count'],'records including static DEM, truncated to 1000, excluded')
