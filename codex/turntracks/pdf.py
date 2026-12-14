import pymupdf,hashlib,sys
from pathlib import Path
f=Path(sys.argv[1])
assert hashlib.sha256(f.read_bytes()).hexdigest()=='bb6ccea27d83d42caeaea2dfaad9c8b0b8e9e12c7e75c103fbf0e09628509bf3'
with pymupdf.open(f)as a:
 for page,k in [(77,217),(229,801),(230,804)]:
  assert k in [q[0]for q in a[page-1].get_images()]
  Path('p'+str(k)+'.jpeg').write_bytes(a.extract_image(k)['image'])
