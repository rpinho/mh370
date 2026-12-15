"""Query NOAA display tracks intersecting the region. Absence is not evidence a search did not happen."""
import urllib.parse,subprocess,json
url='https://gis.ngdc.noaa.gov/arcgis/rest/services/web_mercator/multibeam_dynamic/MapServer/0/query'
q=dict(f='json',geometry='90.8,-36.2,93.1,-34.5',geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='false',where='1=1')
def fetch(q,name):
 uri=url+'?'+urllib.parse.urlencode(q)
 print(uri,flush=True)
 subprocess.run(['curl','-fsSL','--max-time','35',uri,'-o',name],check=True)
 d=json.load(open(name))
 print('N',len(d.get('features',[])),d.get('exceededTransferLimit'),d.get('error'))
 return d['features']
if __name__=='__main__':
 data=fetch(q,'ncei.json')
 for d in data[:2]:print(d)
if __name__=='__main__':
 detail=fetch(dict(q,returnGeometry='true',outSR=4326),'ncei_track.json')
