from pathlib import Path
import fitz
for p in Path('.').glob('*.pdf'):
 d=fitz.open(p)
 s='\n'.join('::%d %s'%(i+1,' '.join(l.split())) for i,pg in enumerate(d) for l in pg.get_text().splitlines() if l.strip())
 p.with_suffix('.txt').write_text(s)
