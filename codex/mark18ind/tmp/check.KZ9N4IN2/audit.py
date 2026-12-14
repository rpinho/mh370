import re,csv,sys,json,random
from html import unescape
from pathlib import Path
def normalize(s):return re.sub('[^a-z0-9]','',s.lower().replace('ﬁ','fi').replace('ﬂ','fl'))
def tags(t):
 x=normalize(t)
 return tuple(any(k in x for k in row.split()) for row in ['oceaninfinity p04s01', 'auv autonomousunderwater underwatersearch seafloor seabed sonar swath sidescan bathymetr multibeam', 'quality qc verified accept reject reacqui excluded contact poi lowprobability', '2018','92407 35823'])
def broad(t): 
 a,b,c,d,e=tags(t)
 return (a or d) and b and c
def controls():
 r=random.Random(981)
 for k in range(4096):
  p=['2018','Ocean Infinity',r.choice(['AUV','side-scan','sonar']),r.choice(['rejected','quality','accepted','verified','reacquired']),'line','35.823 S','92.407 E']
  r.shuffle(p)
  t=' '.join(p)
  z=''.join(r.choice([' ','','\n','-'])+c for c in t)
  assert all(tags(z)) and broad(z)
  s=''.join(r.sample(t,len(t)))
  assert not broad(s)
  assert not broad(z.lower().replace('2','3').replace('o','w'))
  assert not broad(t.replace('2018','2016').replace('Ocean Infinity','old campaign'))
 print('candidate filter 4096 injected marks, 4096 scrambled negatives, 4096 damaged era and name, 4096 earlier campaign')
def pages(f,engine):
 if f.suffix=='.html':
  s=f.read_text(errors='replace')
  yield unescape(re.sub('<[^>]+>',' ',re.sub('(?is)<(script|style).*?</\\1>','',s)));return
 if engine=='mu':
  import fitz
  with fitz.open(f) as pdf:
   for page in pdf:yield page.get_text()
 else:
  import pypdfium2 as pdfium
  pdf=pdfium.PdfDocument(str(f))
  for i in range(len(pdf)):
   p=pdf[i];t=p.get_textpage();yield t.get_text_bounded();t.close();p.close()
  pdf.close()
def scan(engine):
 with open(engine+'.csv','w') as out:
  w=csv.writer(out,lineterminator='\n')
  w.writerow(['record','page','chars','operator','sensor','review','era','geo','joint'])
  for f in sorted(Path('raw').iterdir()):
   if f.suffix not in ('.html','.pdf'):continue
   for i,t in enumerate(pages(f,engine),1):
    w.writerow([f.name,i,len(normalize(t)),*map(int,tags(t)),int(broad(t))])
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
 else:scan(sys.argv[1])
