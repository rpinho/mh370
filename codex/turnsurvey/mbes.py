from pathlib import Path
import subprocess,hashlib,concurrent.futures,zipfile,shutil
root=Path('../raw')
url='https://files.ausseabed.gov.au/survey/MH370-MultibeamEchoSounder-MBES-SearchPhase-1-BackscatterGrids-30m-2017.zip'
size=583119653
def fetch(i):
 k=min(i+24000000,size)
 f=root/f'part{i}'
 if not f.exists() or f.stat().st_size!=k-i:subprocess.run(['curl','--max-time','160','--retry','3','-fsSL','--max-filesize',str(k-i),'--range',f'{i}-{k-1}',url,'-o',f],check=True)
 assert f.stat().st_size==k-i
 print('complete',i,flush=True)
 return f
with concurrent.futures.ThreadPoolExecutor(5)as pool:parts=list(pool.map(fetch,range(0,size,24000000)))
with open(root/'mbes.zip','wb')as h:
 for f in parts:h.write(f.read_bytes())
with open(root/'mbes.zip','rb')as f:print('sha256',hashlib.file_digest(f,'sha256').hexdigest())
with zipfile.ZipFile(root/'mbes.zip')as z:
 for j,r in enumerate(z.infolist()):
  print(j,r.filename,r.file_size)
  if r.filename.endswith('.tif'):
   with z.open(r)as src,open(root/f'grid{j}.tif','wb')as dest:shutil.copyfileobj(src,dest)
