"""Fetch visualization mosaics for coverage testing, WMS 1.1.1, CRS EPSG:4326, Geoscience Australia."""
from pathlib import Path
import subprocess as sp,sys
layers={
 'dt':'Inverse_Deep_Tow__SSS',
 'au':'Inverse_Autonomous_Underwater_Vehicle__SSS',
 'dh':'Wide_DHJ__SAS',
 'ph':'Wide_GoPhoenix__SAS'}
regions={'west':'91.08,-35.82,91.44,-35.54','center':'92.20,-36.08,92.56,-35.80','east':'92.6,-35.74,92.96,-35.46'}
def download(reg,k,w=1440,h=1120):
 b=regions[reg]
 name=f'ausseabed:MH370_Phase_2_Sonar_Imagery_Backscatter_{layers[k]}__5m_2018'
 url=f'https://warehouse.ausseabed.gov.au/geoserver/ausseabed/wms?service=WMS&version=1.1.1&request=GetMap&layers={name}&styles=&srs=EPSG:4326&bbox={b}&width={w}&height={h}&format=image/png&transparent=true'
 path=Path(f'{reg}_{k}_{w}.png')
 if path.exists() and path.read_bytes()[:4]==b'\x89PNG':return
 cp=sp.run(['curl','--max-time','90','-LsS',url,'-w','%{http_code}','-o',str(path)],capture_output=True,text=True)
 print(path,cp.stdout,cp.stderr,path.stat().st_size if path.exists() else 0,flush=True)
if __name__=='__main__':
 for reg in regions:
  for k in layers:
   download(reg,k)
