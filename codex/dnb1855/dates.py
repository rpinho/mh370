from fetch import *
def urls():
 files=json.load(open('../../native1855/src/sources.json'))
 a=[]
 for name,info in files.items():
  if name=='2014-03-07.npz':continue
  for orig,h in info:
   n=orig.replace('MOD','DNB')
   a.append('https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/'+n.split('.')[0]+'/'+n)
 return a
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:list(pool.map(get,urls()))
