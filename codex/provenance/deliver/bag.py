from pathlib import Path
import subprocess,sys,hashlib
sys.path.insert(0,'lib')
import h5py
if __name__=='__main__':
 url='https://data.csiro.au/dap/ws/v2/collections/46248/data/56912170'
 p=Path('broken.bag')
 if not p.exists():
  subprocess.run(['curl','-fsSL','--max-time','60','--max-filesize','10970906','-H','Accept: application/x-hdf',url,'-o',str(p)],check=True)
 print(len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest())
 with h5py.File(p,'r') as f:
  k=f['BAG_root']
  print(list(k),k['elevation'].shape,list(k['elevation'].attrs.items()))
  xml=k['metadata'][:].tobytes().rstrip(b'\x00')
  Path('broken.xml').write_bytes(xml)
