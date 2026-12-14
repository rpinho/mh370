from gather import *
def piece(k,a,b):
 z=json.loads((raw/'ZIP.status').read_text())
 u=z['url']
 assert 0<=a<=b<int(z['size']) and b-a<4000000
 headers={'Range':f'bytes={a}-{b}'}
 with requests.get(u,headers=headers,stream=True,timeout=20) as r:
  status=dict(url=u,code=r.status_code,mime=r.headers.get('Content-Type'),size=r.headers.get('Content-Length'),contentRange=r.headers.get('Content-Range'),modified=r.headers.get('last-modified'),headers=headers)
  if r.status_code==206 and status['contentRange']==f"bytes {a}-{b}/{z['size']}":
   data=r.content
   assert len(data)==b-a+1
   status.update(sha256=hashlib.sha256(data).hexdigest(),n=len(data))
   (raw/k).write_bytes(data)
  print(status)
  (raw/(k+'.status')).write_text(json.dumps(status))
if __name__=='__main__':
 size=int(json.loads((raw/'ZIP.status').read_text())['size'])
 piece('end',size-65536,size-1)
 base='https://warehouse.ausseabed.gov.au/geoserver/ows?request=DescribeFeatureType&service=WFS&version=2.0.0&typenames=ausseabed:MARINEDATAREGISTER_'
 batch({k:base+k+'_INDEX' for k in ['COMPILATIONS','ACQUISITIONS']})
