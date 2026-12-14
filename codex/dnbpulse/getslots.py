from ocean import read
import re,concurrent.futures as cf,json
from pathlib import Path
def get(slot):
 u=re.search('href="(https:[^"]*20140307T'+slot+'[0-9]*.L1A.nc)"',Path('O066.html').read_text())[1]
 read(u)
 return [slot,u]
if __name__=='__main__':
 slots=[t for t,count,other in json.load(open('screen.json'))if count]
 print('selected',len(slots))
 with cf.ThreadPoolExecutor(2)as pool:data=list(pool.map(get,slots))
 json.dump(data,open('more.json','w'),indent=1)
