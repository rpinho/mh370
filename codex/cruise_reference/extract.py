import pymupdf,hashlib,csv,sys
from pathlib import Path
p=Path(sys.argv[1]);assert hashlib.sha256(p.read_bytes()).hexdigest()=='f6450fa13ae0da776f5fa7ba225acd7daf6f311f136f0f7207c3d4efe4fb8f9b'
d=pymupdf.open(p);w=csv.writer(sys.stdout,lineterminator='\n');w.writerow('page day utc channel unit code observed'.split())
for i in range(18,41):
 for line in d[i].get_text('text',sort=True).splitlines():
  q=line.split()
  if len(q)<10 or q[0] not in ['7/03/2014','8/03/2014'] or q[7]!='RX':continue
  if (q[2]=='IOR-R1200-0-36ED'and ('17:06:19'<=q[1]<'17:08:19'or '19:41'<=q[1]<'22:42' or '00:10'<=q[1]<'00:11')) or q[1]=='23:15:02.032':
   w.writerow([i+1,q[0][0],q[1],q[2],q[5],q[8],q[-1 if q[6]=='C-Channel'else -2]])
