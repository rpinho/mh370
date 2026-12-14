from pathlib import Path
from urllib.parse import urlencode
import json,subprocess,concurrent.futures
bbox='87.8,-38.7,89.9,-36.95'
q=dict(f='json',geometry=bbox,geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true',where='1=1',outSR=4326)
noaa='https://gis.ngdc.noaa.gov/arcgis/rest/services/web_mercator/'
urls=dict(register='https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=ausseabed:MARINEDATAREGISTER_ACQUISITIONS_INDEX&outputFormat=application/json&bbox='+bbox+',EPSG:4326',ncei=noaa+'multibeam_dynamic/MapServer/0/query?'+urlencode(q),ngdc=noaa+'?f=json',ows='https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&request=GetCapabilities')
urls.update(trackdefs=noaa+'trackline_combined_dynamic/MapServer?f=json',back=urls['register'].replace('MARINEDATAREGISTER_ACQUISITIONS_INDEX','Southern_Indian_Ocean__MH370__Backscatter__30m_2017_L0_Coverage'),depth=urls['register'].replace('MARINEDATAREGISTER_ACQUISITIONS_INDEX','Southern_Indian_Ocean__MH370__Bathymetry__150m_2017_L0_Coverage'))
urls.update(trackline=noaa+'trackline_combined_dynamic/MapServer/0/query?'+urlencode(q),compilations=urls['register'].replace('MARINEDATAREGISTER_ACQUISITIONS_INDEX','MARINEDATAREGISTER_COMPILATIONS_INDEX'),wcs='https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WCS&request=GetCapabilities&version=2.0.1')
Path('../raw').mkdir(exist_ok=True)
def fetch(pair):
 name,url=pair
 path=Path('../raw')/name
 if not path.exists():
  subprocess.run(['curl','--retry','2','--max-time','90','-fsSL',url,'-o',str(path)],check=True)
 print(name,path.stat().st_size,flush=True)
with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(fetch,urls.items()))
