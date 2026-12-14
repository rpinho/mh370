from pathlib import Path
import gzip,json
for name in ('register','trackline','ncei','back','depth'):
 b=Path('../raw/'+name).read_bytes()
 Path(name+'.json.gz').write_bytes(gzip.compress(b,mtime=0))
for name in ('sc1','sc2','sc3','sc4','phase1','phase2','phase3'):
 src=Path('../raw/'+name+'.js')
 if not src.exists():
  import subprocess
  subprocess.run(['curl','-fsSL','https://raw.githubusercontent.com/trise5631/trise5631.github.io/3e88c149b2a5e3a6bc64f89bc598e380b1e4585f/'+name+'.js','-o',src],check=True)
Path('tracks.json.gz').write_bytes(gzip.compress(json.dumps({name:json.JSONDecoder().raw_decode(Path('../raw/'+name+'.js').read_text().split('(',1)[1])[0]['data'] for name in ('sc1','sc2','sc3','sc4','phase1','phase2','phase3')},sort_keys=True).encode(),mtime=0))
