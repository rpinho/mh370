from pathlib import Path
import requests,concurrent.futures,json
base='https://services1.arcgis.com/wfNKYeHsOyaFyPw3/ArcGIS/rest/services/7thArc_SingleLine/FeatureServer'
meta='https://www.arcgis.com/sharing/rest/content/items/4c94d33cfc144f7d8b78943dee56e29b'
requests_={'service.json':base+'?f=json','layer.json':base+'/0?f=json','item.json':meta+'?f=json','arc.json':base+'/0/query?where=1%3D1&outFields=*&returnGeometry=true&f=json','org.json':'https://www.arcgis.com/sharing/rest/portals/wfNKYeHsOyaFyPw3?f=json','geo.json':base+'/0/query?where=1%3D1&returnGeometry=true&outSR=4326&f=geojson'}
requests_["precision.json"]=base+"/0/query?where=FID%3D1&outFields=FID&geometryPrecision=9&returnGeometry=true&outSR=4326&f=pjson"

def get(name):
 p=Path('raw')/name
 if p.exists():return
 try:
  r=requests.get(requests_[name],timeout=40);print(name,r.status_code,len(r.content),r.text[:240],flush=True)
  if r.ok and 'error'not in r.json():p.write_bytes(r.content)
 except Exception as e:print(e)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(get,requests_))
