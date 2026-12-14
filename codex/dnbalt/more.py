from ocean import read
from fetch import get
from pathlib import Path
import datetime as dt,re,json,concurrent.futures as cf
def fetch(k):
 day=dt.datetime.strptime(k.split(".")[1][1:],'%Y%j')
 hrs=k.split(".")[2]
 path='O'+day.strftime('%j')+'.html'
 u='https://oceandata.sci.gsfc.nasa.gov/directdataaccess/Level-1A/SNPP-VIIRS/2014/'+day.strftime('%d-%b-%Y')+'/'
 get((path,u))
 w=re.search('href="(https:[^"]*'+day.strftime('%Y%m%d')+'T'+hrs+'[0-9]*.L1A.nc)"',Path(path).read_text())[1]
 read(w)
 return [k,u,w]
files=[r.split()[1]for r in Path('RAW_C2').read_text().splitlines()if 'VNP02' in r][:9]
with cf.ThreadPoolExecutor(2)as pool:docs=list(pool.map(fetch,files))
json.dump(docs,open('ocean.json','w'),indent=1)
