from pathlib import Path
import hashlib,csv,re,sys,pymupdf
p=Path(sys.argv[1])
assert hashlib.sha256(p.read_bytes()).hexdigest()=='f6450fa13ae0da776f5fa7ba225acd7daf6f311f136f0f7207c3d4efe4fb8f9b'
doc=pymupdf.open(p)
a=[]
for j in (39,40):
 parts=re.split(r'7/03/2014 (\d+:\d+:\d+\.\d+)\n',doc[j-1].get_text())
 for stamp,text in zip(parts[1::2],parts[2::2]):
  if not '18:25'<=stamp<'18:29':continue
  m=re.match(r'IOR-([TR](?:1200|600))[^\n]*\n.*?([0-9]{2,3})\n([0-9]{4,5})\n',text,re.S)
  if m:a.append([str(j),stamp,*m.groups(),str(int('Subsequent Signalling Unit' in text))])
b=list(csv.reader(open('early_log.csv')))[1:]
assert a==b and len(a)==13
print('13 rows agree with log pages 39 and 40. SHA256',hashlib.sha256(p.read_bytes()).hexdigest())
