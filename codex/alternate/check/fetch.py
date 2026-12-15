from pathlib import Path
import subprocess,sys,concurrent.futures as cf,hashlib
base='https://thredds.nci.org.au/thredds/'
cat=base+'catalog/catalogs/gb6/BRAN/'
root=base+'dodsC/gb6/BRAN/'
def get(pair):
 f,u=pair
 if Path(f).is_file():return
 p=subprocess.run(['curl','--http1.1','-gsSL','--max-time','65','--max-filesize','12000000','-o',f+'.part','-w','%{response_code} %{size_download}',u],capture_output=True)
 print(f,p.stdout.decode(),p.stderr.decode()[:120],flush=True)
 if not p.returncode and p.stdout.startswith(b'200'):
  Path(f+'.part').rename(f)
def batch(q):
 with cf.ThreadPoolExecutor(3) as e:list(e.map(get,q.items()))
if __name__=='__main__':
 batch({'cat':cat+'catalog.xml','cat20':base+'catalog/gb6/BRAN/BRAN2020/catalog.xml','u.dds':root+'BRAN2020/daily/ocean_u_2014_03.nc.dds','u.das':root+'BRAN2020/daily/ocean_u_2014_03.nc.das','v.dds':root+'BRAN2020/daily/ocean_v_2014_03.nc.dds'})
