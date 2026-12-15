"""Rebuild from official GeoTIFF prefixes and independent published model. Requires curl."""
import pathlib,hashlib,subprocess,sys,json
from pathlib import Path
from over import head
from survey import url
p=Path('../mh370')
p.mkdir(exist_ok=True)
commit='56af9a46c34eb6349385c6e5fbec6ea43a856124'
def check(path,sha):
 assert hashlib.sha256(path.read_bytes()).hexdigest()==sha, f'Check changes to {path}'
for name,sha in [('atsb_coverage','80fc16f515ddd70369e3784c72936acc7ab0416bd30366e5ed23e074f6e96858'),('oi_coverage','59a284793ed72f0d586956ad25dc896d0a4e2dfb531d5d4da933c4beb7f89d0b'),('posterior_runs','90125773c042c4303627628eeb6b47312585897427097463a796a77a94f2116b')]:
 f=p/f'{name}.geojson'
 if not f.exists():subprocess.run(['curl','-fsSL','-o',str(f),f'https://raw.githubusercontent.com/arniXIII/mh370/{commit}/out/{f.name}'],check=True)
 check(f,sha)
for i,(m,sha) in enumerate([(14,'d854b4cfb5798cadd5a9e0199bb894d71a066828a0b3362763de2b568e4f0f4c'),(56,'b00de9db142c1257d474b90d79b5e126a6a42474a5d4834f2b88a84f74505452'),(6,'648507251b2136237f7cd07662b0a5e258a6a85648665316671d1671be12c963'),(13,'22c3bb0ee5ff88df540066865207746b5efb54af80f48d595a49a94d23c426d8')]):
 head(i,m*1024**2)
 check(Path(f'{i}.tif'),sha)
dt=Path('dt.geojson')
if not dt.exists():subprocess.run(['curl','-fsSL','-o',str(dt),url('dt')],check=True)
g=json.loads(dt.read_bytes())['features'][0]['geometry']
print('Vector hash',hashlib.sha256(json.dumps(g,sort_keys=True).encode()).hexdigest(),flush=True)
for k in ['dh','ph']:
 f=Path(k+'.geojson')
 if not f.exists():subprocess.run(['curl','-fsSL','-o',str(f),url(k)],check=True)
for script in ['globalcheck','sweep','candidates','compare','native','conservative','areas','extra','track','plot']:
 subprocess.run([sys.executable,script+'.py'],check=True)
