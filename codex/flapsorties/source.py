from pathlib import Path
import pymupdf as pdf
from PIL import Image
from io import BytesIO
import numpy as np,hashlib,json,csv
files={
'operational.pdf':('https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf','disposition/2017c.pdf'),
'drift2.pdf':('https://www.atsb.gov.au/sites/default/files/media/5772655/mh370_ocean_driftii_final.pdf','flapleeway/public2.pdf')}
def load():
 out={}
 for f,(u,p)in files.items():
  k=Path('raw')/f
  out[f]=dict(official_url=u,original_pdf_local_cache=p,sha256=hashlib.sha256(k.read_bytes()).hexdigest())
 Path('sources.json').write_text(json.dumps(out,indent=2)+'\n')
 return pdf.open('raw/operational.pdf'),pdf.open('raw/drift2.pdf')
op,cs=load()
def img(j):
 d=cs if j==90 else op
 return np.asarray(Image.open(BytesIO(d.extract_image(j)['image'])).convert('RGB'),float)
def save(n,rows):
 with open(n+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:'%.10g'%v if isinstance(v,(float,np.floating))else v for k,v in r.items()})
