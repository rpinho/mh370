from urllib.parse import urlencode
from pathlib import Path
import subprocess
path='https://gis.ngdc.noaa.gov/arcgis/rest/services/web_mercator/multibeam_dynamic/MapServer/0/query'
q=dict(f='json',geometry='92.8,-35.0,95.9,-32.5',geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',outFields='SURVEY_YEAR',returnGeometry='true',outSR=4326,where='1=1')
url=path+'?'+urlencode(q)
Path('research/noaa.url').write_text(url+'\n')
subprocess.run(['curl','-fsSL','--max-time','35',url,'-o','research/noaa.json'],check=True)
