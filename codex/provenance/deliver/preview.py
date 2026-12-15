from ga import *
with zipfile.ZipFile(Remote()) as z:
 for f in ['copyright.txt','SI46/SI46_45m.tfw','SI46/SI46_45m.tif']:
  d=z.read(f)
  print(f,z.getinfo(f).date_time,len(d),d[:225])
  Path(Path(f).name).write_bytes(d)
