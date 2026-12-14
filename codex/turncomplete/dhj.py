from pathlib import Path
import sys,os,subprocess,zlib,struct,hashlib,concurrent.futures
here=Path.cwd();os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from archive import url
from raster import Raster
a=4911292538;end=a+162406865
def get(x):
 y=min(x+28000000,end);f=Path(f'parts/{x}-{y}')
 if not f.exists():
  subprocess.run(['curl','--retry','3','--max-time','150','-fsSL','--max-filesize',str(y-x),'--range',f'{x}-{y-1}',url,'-o',str(f)+'.tmp'],check=True)
  Path(str(f)+'.tmp').rename(f)
 b=f.read_bytes();assert len(b)==y-x
 return b,hashlib.sha256(b).hexdigest()+'  '+str(f)
with concurrent.futures.ThreadPoolExecutor(3)as pool:parts=list(pool.map(get,range(a,end,28000000)))
body=zlib.decompress(b''.join(t[0]for t in parts),-15);assert len(body)==162628201
header=struct.unpack_from('<4s5H3I2H',body)
i=30+header[-2]+header[-1]
img=zlib.decompress(body[i:],-15)
assert img.startswith(Raster(2,0).data)
print('DHJ size',len(img))
Path('dhj_full.tif').write_bytes(img)
if (here/'dhj.txt').exists():assert (here/'dhj.txt').read_text()=='\n'.join(t[1]for t in parts)+'\n'
(here/'dhj.txt').write_text('\n'.join(t[1]for t in parts)+'\n')
