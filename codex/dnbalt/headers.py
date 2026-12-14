from tarprobe import *
sizes={e.find('{*}Key').text:int(e.find('{*}Size').text) for e in et.parse('allnoaa.xml').iterfind('.//{*}Contents')}
def probe(k):
 i=0;out=[]
 while i+512<sizes[keys[k]]:
  try:r=hdr(k,i)
  except tarfile.EOFHeaderError:break
  if '_t185' in r[2] or '_t190' in r[2]:print('focus',r,flush=True)
  out.append(r);i+=512*((r[3]+511)//512+1)
 print(k,len(out),flush=True)
 return out
with cf.ThreadPoolExecutor(4)as pool:results=list(pool.map(probe,range(len(keys))))
json.dump(sum(results,[]),open('headers.json','w'),indent=1)
