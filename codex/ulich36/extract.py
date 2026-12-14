import json,hashlib,sys,csv
from pathlib import Path
p=Path(sys.argv[1]);f=json.loads(p.read_bytes())['features']
data={};points=[];marks=[]
for row in f:
 a=row['properties']
 if a.get('group')!='satroute':continue
 assert a['precision']=='unverified'
 if a['kind']=='line':points=row['geometry']['coordinates']
 if a['kind']=='mark':marks.append([a['label'],*row['geometry']['coordinates']])
 if a['kind']=='end':data['end']=row['geometry']['coordinates']
data['hash']=hashlib.sha256(p.read_bytes()).hexdigest()
labels={tuple(row[1:]):row[0]for row in marks}
assert len(labels)==5 and len(points)==13
data['line']=[[labels.get(tuple(p)),*p] for p in points]
data['url']='https://mh370map.com/data/routes.geojson'
Path('trace.json').write_text(json.dumps(data,indent=2)+'\n')
