"""Run with Python, curl, NumPy, SciPy, Matplotlib, PyProj and Shapely."""
import hashlib,subprocess,sys,numpy as np
from pathlib import Path
from over import head
for i in range(4):
 if not Path(f'{i}.tif').exists():head(i,2**21)
def run(script):subprocess.run([sys.executable,script+'.py'],check=True)
run('north')
hashes=['bbd05cf6097ac9b1f89ea29d2542c1b7b67ee46848393895f5a9e43fa1f621e5','b5e373e281d3256db6538cbcf54997fb407b4135683c3b0cd46be40a4d946e03','d78cf712518257f7d22e6868c4e6026a83f55c0ef7f3de06badc0c3334d1b6bc','5647f05ec18958947d32874eeb788fa396a05d0bab7c1b71f112ceb7e9b31eee']
for i,h in enumerate(hashes):
 assert hashlib.sha256(np.load(f'native{i}.npz')['z'].tobytes()).hexdigest()==h
run('inspect_native');run('extension')
run('track')
for path,url,h in [('areas.geojson','https://mh370map.com/data/search_areas.geojson','0eedfc253516d7ba29d767fc98cb610015adf80795ced74b446091374b2e3370'),('ais.json','https://mh370map.com/api/live','c568e49adc301287a2b5746184f6056ecb1cd7c8b7528e375e4b4b9c48812522')]:
 if not Path(path).exists():subprocess.run(['curl','-fsSL',url,'-o',path],check=True)
 if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=h:print(path,'dynamic feed changed since snapshot, check new coverage')
run('later')
