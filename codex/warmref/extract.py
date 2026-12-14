import pymupdf,hashlib,sys
from pathlib import Path
p=Path(sys.argv[1]);assert hashlib.sha256(p.read_bytes()).hexdigest()=='f6450fa13ae0da776f5fa7ba225acd7daf6f311f136f0f7207c3d4efe4fb8f9b'
d=pymupdf.open(p)
s='\n'.join(d[i].get_text()for i in [38,39,40])
for t in ['18:25:27.421','18:25:34.461','18:27:03.905','18:27:04.405','18:27:08.404','18:28:05.904','18:28:14.904','00:19:29.416','00:19:37.443']:
 a=s.split('/03/2014 '+t+'\n')[1].splitlines()
 assert a[4]=='R-Channel RX'
 j=6+int(a[6]=='(SSU)')
 print(t,a[0],int(a[j]),int(a[j+1]))
