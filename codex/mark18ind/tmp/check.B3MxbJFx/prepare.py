from pathlib import Path
from hashlib import sha256
from shutil import copyfile
import csv,json,re
def digest(f):return sha256(f.read_bytes()).hexdigest()
base=Path('../..')
raw=Path('raw')
sources={}
def add(n,u,p=None,hash=None):
 f=raw/n
 if p is not None:copyfile(p,f)
 if not f.exists():return
 if hash:assert digest(f)==hash
 sources[n]=u
for n in ['seed','more','more2','extra']:
 for line in Path(n+'.tsv').read_text().splitlines():add(*line.split('\t'))
for row in csv.DictReader((base/'flapregistry/src/sources.csv').open()):
 n=row['file']
 if not re.fullmatch('(?:2\\.6[AB]|A-[12]|[B-W])\\.pdf|applist.html',n):continue
 add('ap'+n,row['url'],base/'flapregistry/raw'/n,row['sha256'])
u=json.loads((base/'surveyinfill/src/sources.json').read_text())
for f in ['u10.pdf','u18.pdf']:add(f,u[f],base/'surveyinfill/src/data'/f)
add('rev.pdf',u['review.pdf'])
for l in (base/'markshipdays/src/reports.tsv').read_text().splitlines():
 k,n,h,url=l.split('\t');add('u'+k+'.pdf',url,base/'markshipdays/src'/n,h)
add('oi19.pdf','https://www.gebco.net/sites/default/files/documents/gebco_sym19_hesling_oceaninfnty.pdf',base/'marknav/src/operator.pdf')
for n in ['oi-2018-sites.geojson','oi-2018-coverage-traced.geojson']:add(n,u[n],base/'surveyinfill/src/data'/n)
add('fit.json','../../markoperator/src/fit.json',base/'markoperator/src/fit.json')
add('grid.tif','https://files.ausseabed.gov.au/survey/Southern%20Indian%20Ocean%20(MH370)%20Bathymetry%202017%20150m.zip',base/'records/grid.tif')
Path('sources.tsv').write_text(''.join(n+'\t'+sources[n]+'\n' for n in sorted(sources)))
Path('inputs.sha256').write_text(''.join(digest(raw/n)+'  raw/'+n+'\n' for n in sorted(sources)))
