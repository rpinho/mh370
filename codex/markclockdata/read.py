from pathlib import Path
import re, csv, pymupdf
from datetime import datetime
from collections import Counter
def parse():
  docs=pymupdf.open('../../markstartup15/src/raw/log.pdf')
  assert len(docs)==47
  rx=[]
  for i,page in enumerate(docs,1):
    if i<3:continue
    words=page.get_text('words')
    for x,y,_,_,w,*_ in words:
        if w!='RX':continue
        group=sorted((x1,y1,w1) for x1,y1,_,_,w1,*_ in words if abs(y1-y)<6)
        head=[v for a,b,v in group if a<x]
        if len(head)!=7:
            print(i,y,group)
        day,t,ch,region,ges,u,typ=head
        assert day in ('7/03/2014','8/03/2014') and region=='IOR' and ges=='305'
        msg=min((b,a,v) for a,b,v in group if a>x)[2]
        code=msg if msg.startswith('0x') else msg[:6]
        nums=[v for a,b,v in group if a>580 and re.fullmatch('-?\\d+',v)]
        if len(nums)!=(1 if typ=='C-Channel' else 2):
            print(i,y,group)
            raise ValueError
        hz,tr=nums[0],nums[1] if len(nums)==2 else '.'
        rx.append([str(i),day,t,ch,u,typ[0],code,hz,tr])
  return rx
def verify():
  rx=parse()
  ref=[x.split() for x in open('tmp/rows.txt')]
  print('content versus geometric extracted rows',len(ref),len(rx))
  if Counter(map(tuple,rx))!=Counter(map(tuple,ref)):
    print('geo-only',Counter(map(tuple,rx))-Counter(map(tuple,ref)))
    print('text-only',Counter(map(tuple,ref))-Counter(map(tuple,rx)))
    raise ValueError
  print('Exact page, date, time, channel, unit, type, code, BFO and BTO multiset match.')
  sorted_rows=sorted(rx,key=lambda r:(r[1],r[2],r[3]))
  def hits(t):return [r for r in rx if r[2]==t]
  for t,ch,code,hz in [('16:00:13.406','36D3','0x15','103'),('16:00:22.906','36D3','0x62','104'),('16:00:27.741','36D7','0x71','86'),('00:19:29.416','36F8','0x10','182'),('00:19:37.443','36F6','0x15','-2')]:
    r,=hits(t)
    assert r[3].endswith(ch) and r[6]==code and r[7]==hz
  with open('messages.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('page date utc channel unit kind code hz bto'.split())
    w.writerows(sorted_rows)
  print('Manual PDF sentinel checks passed, pp. 3 and 41.')
  print('Distinct receive times',len({(r[1],r[2]) for r in rx}))
  print('Counts',Counter((r[3],r[4]) for r in rx))
if __name__=='__main__':verify()
