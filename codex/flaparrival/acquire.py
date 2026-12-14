from slicecheck import *
from concurrent.futures import ThreadPoolExecutor
import shutil
def get(name):
 dest=Path('../validated')/name
 original=Path('../../flapnative/validated')/name
 if original.is_file():
  assert valid(name,original.read_bytes())
  return 'reuse',name
 if not dest.is_file():
  src=Path('../slices')/name
  if not src.is_file():join(name)
  assert valid(name,src.read_bytes())
  shutil.copyfile(src,dest)
 assert valid(name,dest.read_bytes())
 return 'extra',name
if __name__=='__main__':
 with ThreadPoolExecutor(2)as p:
  for row in p.map(get,sys.argv[1:]):print(row,flush=True)
