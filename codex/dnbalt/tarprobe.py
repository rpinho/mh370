from fetch import *
import tarfile,gzip
raw=Path('../raw')
keys=[t.text for t in et.parse('allnoaa.xml').iterfind('.//{*}Key') if t.text.endswith('tar') and '20140424' in t.text]
def part(k,start,length):
 url='https://noaa-jpss.s3.amazonaws.com/'+keys[k]
 path=raw/f'T{k}_{start}_{length}'
 if not path.exists():
  status=subprocess.run(['curl','-fsS','--retry','2','--max-time','120','-r',f'{start}-{start+length-1}',url,'-o',str(path)+'.part','-w','%{http_code}'],check=True,capture_output=True)
  assert status.stdout==b'206'
  Path(str(path)+'.part').rename(path)
 assert path.stat().st_size==length
 return path
def hdr(k,i):
 info=tarfile.TarInfo.frombuf(part(k,i,512).read_bytes(),'utf-8','strict')
 return [k,i,info.name,info.size]
if __name__=='__main__':
 for k,u in enumerate(keys):
  print(hdr(k,0))
