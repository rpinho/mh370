"""Check table fields against native text from GA's PDF, including swapped coordinates."""
from pathlib import Path
import hashlib,csv,re,pymupdf
pdf=Path('GA.pdf')
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='1812498a5735463293cc125a3b7d964d823d2d581100af337d8650e1254220bd'
d=pymupdf.open(pdf)
seen=[]
for page in [13,14,15,16,17,18,19]:
 text=' '.join(d[page].get_text().split())
 sc={13:1,14:1,15:2,16:3,17:3,18:4,19:4}[page]
 for m in re.finditer(r'(?<!\S)(\d{1,2}\^?) (-?\d{2}\.\d+) (-?\d{2}\.\d+) (\d+) (\d+) ([12345])(?=\s)',text):
  seen.append([str(sc),str(page),*m.groups()])
base=list(csv.reader(open('minchin.csv')))[1:]
for row in base:
 if row not in seen:print('Only in CSV',row)
for row in seen:
 if row not in base:print('Only in PDF',row)
assert base==seen and len(seen)==70
print('All 70 GA table rows match native PDF text in order and signs as printed.')
