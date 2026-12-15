from index import *
urls={'MNF':'https://data.csiro.au/dap/ws/v2/collections/46248','mnffiles':'https://data.csiro.au/dap/ws/v2/collections/46248/data','register':'https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=ausseabed:MARINEDATAREGISTER_ACQUISITIONS_INDEX&outputFormat=application/json&bbox=90.75,-36.25,93.25,-34.45,EPSG:4326'}
def grab(x):
 k,v=x
 p=pathlib.Path(k+'.json')
 if not p.exists():subprocess.run(['curl','-fsSL','-H','Accept: application/json','--max-filesize','5000000','--max-time','35',v,'-o',str(p)])
 if p.exists(): print(k,p.stat().st_size,p.read_text()[:300],flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(grab,[('register',urls['register'])]))
