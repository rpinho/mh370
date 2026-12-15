"""Verify public inputs by hash and compare generated tables against frozen outputs."""
from pathlib import Path
import argparse,hashlib,csv,subprocess
import audit,tracks

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--fetch',action='store_true',help='fetch missing static source files at URLs in sources.csv')
 args=ap.parse_args()
 for x in csv.DictReader(open('sources.csv')):
  p=Path(x['file'])
  if p.name!=x['file'] or not x['url'].startswith('https://'):raise ValueError('unexpected file or URL')
  if p.suffix=='.js' and not p.exists() and (Path('../seabed')/p).exists():p=Path('../seabed')/p
  if p.name=='ais-snapshot.json' and not p.exists():
   print('Skipping December 2026. The original rolling AIS feed is unavailable in this directory.')
   continue
  if args.fetch and not p.exists():
   data=subprocess.check_output(['curl','--max-time','150','--max-filesize','65000000','--proto','=https','-fsSL',x['url']])
   if hashlib.sha256(data).hexdigest()!=x['sha256']:raise ValueError(f'{p} changed. Refusing to substitute.')
   p.write_bytes(data)
  if hashlib.sha256(p.read_bytes()).hexdigest()!=x['sha256']:raise ValueError(f'{p} changed.')
 def check(name,data):
  baseline=list(csv.DictReader(open(name)))
  assert len(data)==len(baseline)
  for i,(a,b) in enumerate(zip(baseline,data)):
   keys={k for k in a if not (k.startswith('dec26_') and not Path('ais-snapshot.json').exists())}
   assert keys==set(b)
   for k in keys:
    aa,bb=a[k],str(b[k])
    if aa==bb:continue
    try: assert abs(float(aa)-float(bb))<1e-6
    except Exception as ex:raise ValueError((name,i,k,aa,bb)) from ex
  print(f'{name} replay matches {len(data)} rows.')
 audit.table=tracks.table=check
 audit.process()
 tracks.main()
if __name__=='__main__':main()
