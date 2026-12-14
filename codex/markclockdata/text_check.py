"""Independent content order extraction from pypdf."""
import logging,re
from pypdf import PdfReader
logging.getLogger("pypdf").setLevel(logging.ERROR)
with open('tmp/rows.txt','w') as f:
 for i,p in enumerate(PdfReader('../../markstartup15/src/raw/log.pdf').pages,1):
    if i<3:continue
    for l in p.extract_text().splitlines():
        if 'Channel RX' in l:
            day,t,ch,region,ges,u,typ,rx,msg,*rest=l.split()
            assert region=='IOR' and ges=='305' and rx=='RX'
            code=msg if msg.startswith('0x') else msg[:6]
            hz=rest[-1 if typ=='C-Channel' else -2]
            tr='.' if typ=='C-Channel' else rest[-1]
            print(i,day,t,ch,u,typ[0],code,int(hz),tr,file=f)
