from tarprobe import *
import hashlib
def grab(off):
 k,i,name,n=hdr(3,off)
 assert name.startswith('SVDNB_npp_d20140424_t185') and name.endswith('_adlc_rp2.h5.gz') and Path(name).name==name
 data=part(k,i+512,n).read_bytes()
 f=gzip.decompress(data)
 assert b'\x89HDF\r\n\x1a\n' in f[:4096]
 dest=raw/name[:-3]
 dest.write_bytes(f)
 return dict(key=keys[3],offset=i+512,length=n,file=dest.name,sha256gzip=hashlib.sha256(data).hexdigest(),sha256=hashlib.sha256(f).hexdigest())
with cf.ThreadPoolExecutor(2)as pool:out=list(pool.map(grab,[1056846848,1095887360]))
json.dump(out,open('sdrfiles.json','w'),indent=1)
