from archive import *
with zipfile.ZipFile(Remote()) as z:
 print(z.read('metadata.txt'))
 with z.open(z.infolist()[0]) as f:
  b=f.read(2**20)
  print(b[:180])
  Path('probe.tif').write_bytes(b)
