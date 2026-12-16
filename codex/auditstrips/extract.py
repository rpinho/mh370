import pymupdf as p,sys,hashlib
from pathlib import Path
a=Path(sys.argv[1])
assert hashlib.sha256(a.read_bytes()).hexdigest()=='69afabf4698c292b462bc6b730f0cc84203d17cd0b1b7ea048bf2abadf8422df'
d=p.open(a)
for j in [34,36,38,41,44]:
 i=d[j-1].get_images()[-1]
 b=d.extract_image(i[0])
 assert b['ext']=='jpeg'and i[2:4]==(672,288)
 Path('sonar%d.jpeg'%j).write_bytes(b['image'])
