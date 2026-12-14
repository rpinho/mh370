from arraydata import *
import hashlib
from pathlib import Path
origins=Path('origins.csv').read_bytes()
assert b'site,x,y' in origins
assert 'native.csv'not in Path('arraydata.py').read_text()
a,b=map(array,['tiles','blocks'])
key=(31,76)
assert b[-1].keys()-a[-1].keys()=={key}
for k,z in b[-1].items():
 if k==key:continue
 assert np.array_equal(a[-1][k],z)
print('shared blocks',len(b[-1])-1,'additional block',key)
assert b[-1].keys()>=require()
for n,x,y in centers():
 z=[q for q in read('samples')if q['pair']==n and int(q['cross'])==0]
 assert len(z)==55 and min(float(q['support'])for q in z)>.95
 assert max(float(q['rowRepeat'])+float(q['colRepeat'])for q in z)==0
 assert len([q for q in read('native')if q['pair']==n and int(q['cross'])==0])==33
 print(n,x,y,'all selected supports and repeats verified')
