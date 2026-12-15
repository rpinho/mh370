from meta import *
import re
urls={'G26':source['elev']+'netcdf/GEBCO_2026.nc','T26':source['tid']+'netcdf/gebco_2026_tid.nc','S24':links['topex']+'SID_V2.4.nc','S27':links['topex']+'SID_V2.7.nc','B27':links['topex']+'SRTM15_V2.7.nc'}
for n in ('19','20','21','22','23','24','25'):
 for c in ('G','T'):
  a=urls[c+'26'].replace('2026','20'+n)
  urls[c+n]=a
def probe(k):
 v=urls[k]
 subprocess.run(['curl','-fsSL','--max-time','22','--max-filesize','65536','-r','0-65535','-D',k+'.head',v,'-o',k+'.start'])
 p=pathlib.Path(k+'.start')
 if p.exists():
  print(k,p.read_bytes()[:15],re.findall('content-range.*',pathlib.Path(k+'.head').read_text(),re.I))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5) as pool:
  list(pool.map(probe,['G26','T26','S24','S27','B27','G25','T25']))
 list(pool.map(run,[])) if False else None
for n in ('19','20','21','22','23','24'):
 urls['T'+n]=urls['T'+n].rsplit('/',1)[0]+'/GEBCO_20'+n+'_TID.nc'
