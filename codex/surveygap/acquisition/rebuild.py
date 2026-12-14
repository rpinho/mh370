"""Optional data rebuild. Run from work/surveygap with PYTHONPATH=src and data pointing at src/data. Writes only to raw/ and src/data in a local clone."""
from align import *
from freeze import build
from regional import extract as regional
from shutil import copyfileobj
import hashlib
if __name__=='__main__':
 Path('raw/parts').mkdir(exist_ok=True,parents=True)
 for lo in (0,714459444,4911292468,5073699403):fetch((lo,lo+1500000))
 selected=[(183000000,195000000),(1700000000,1717000000),(4944292468,4964292468)]
 prev=['../simsmall/raw/parts','../simsmall/raw/parts','../north/parts']
 for ix,(folder,(a,b))in enumerate(zip(prev,selected)):
    p=Path(folder)/f'{a}-{b}'
    if not p.is_file():p=fetch((a,b))
    extract(ix,[p])
 if not Path('raw/gp.zip').exists():gather(5073699484,5741835430)
 def check(p,expected):
    with open(p,'rb')as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==expected
 check('raw/gp.zip','0d4eb3a572c7e335f358f5564293185c7f652f3f6d364e4a89eb730dcc837647')
 with ZipFile('raw/gp.zip')as z,z.open(z.filelist[0])as f,open('raw/gp.tif','wb')as w:copyfileobj(f,w)
 check('raw/gp.tif','2d645bb83c4608d721b708b2a96093286c006ccf9219b2a43d307afe9b2858f1')
 for f in ('gp','tiles0','tiles1','tiles2'):build(f)
 import os
 os.chdir('src')
 regional()
