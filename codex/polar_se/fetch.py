from pathlib import Path
import subprocess,hashlib
for var in ('hgt','uwnd','vwnd','air'):
 for name,folder in [('R1','ncep.reanalysis/pressure'),('R2','ncep.reanalysis2/pressure')]:
  base='https://psl.noaa.gov/thredds/dodsC/Datasets/'+folder+'/'+var+'.2014.nc'
  suffix='.ascii?'+var+'[263:1:265][0:1:10][30:1:52][34:1:40]'
  f=Path(name+'_'+var+'.txt')
  if not f.exists():subprocess.run(['curl','--http1.1','-gfsSL','--max-time','45','--retry','2','--max-filesize','500000',base+suffix,'-o',str(f)],check=True)
  print(f,hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
