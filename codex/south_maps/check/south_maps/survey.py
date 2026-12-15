from pathlib import Path
import subprocess,json
layers={
 'dt':'Inverse_Deep_Tow__SSS',
 'au':'Inverse_Autonomous_Underwater_Vehicle__SSS',
 'dh':'Wide_DHJ__SAS',
 'ph':'Wide_GoPhoenix__SAS'}
def url(k):
 name=f'ausseabed:MH370_Phase_2_Sonar_Imagery_Backscatter_{layers[k]}__5m_2018_L0_Coverage'
 return f'https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&version=1.0.0&request=GetFeature&typeName={name}&outputFormat=application/json'
if __name__=='__main__':
 for k in layers:
  file=Path(f'{k}.geojson')
  if not file.exists():
   r=subprocess.check_output(['curl','-fSLs','--max-time','120',url(k)])
   if r[:1]!=b'{':
    print(k,'missing',r[:400])
    continue
   file.write_bytes(r)
  j=json.loads(file.read_text())
  print(k,len(j['features']),file.stat().st_size,str(j['features'][0]['properties'])[:300])
