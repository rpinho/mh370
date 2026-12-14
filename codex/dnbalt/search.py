from fetch import *
roots=['https://noaa-jpss.s3.amazonaws.com/?list-type=2&delimiter=/&prefix=SNPP/VIIRS/','https://noaa-nesdis-snpp-pds.s3.amazonaws.com/?list-type=2&delimiter=/&prefix=reprocessed/']
q={str(i)+'pr.xml':s for i,s in enumerate(roots)}
q['class.html']='https://www.class.noaa.gov/search/RPVIIRSSDR'
for k in ('VIIRS','VNP','DNB','L1A','SNPP'):
 q[k+'coll.json']=f'https://cmr.earthdata.nasa.gov/search/collections.json?short_name=*{k}*&options%5Bshort_name%5D%5Bpattern%5D=true&page_size=2000'
def find(k):
 get((k,q[k]))
 if k.endswith('.xml'):print([e.text for e in et.parse(k).iterfind('.//{*}Prefix')])
 if k.endswith('.json'):
  z=[r['short_name']for r in json.load(open(k))['feed']['entry']]
  print(k,len(z),[n for n in z if ('DNB' in n or 'L1A' in n or n.startswith('VNP01')) and ('VIIRS' in n or n.startswith('VNP') or 'DNB' in n)])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(5)as pool:list(pool.map(find,q))
 json.dump(q,open('inventory.json','w'),indent=1)
