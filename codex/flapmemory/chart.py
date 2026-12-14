import pymupdf,sys
from pathlib import Path
d=pymupdf.open('../../flapgauge/src/raw/swac.pdf')
assert '55.489833' in d[28].get_text() and 'Figure 2-17' in d[33].get_text()
im=pymupdf.Pixmap(d,266)
assert (im.width,im.height,im.n)==(886,570,3)
sys.stdout.buffer.write(im.samples)
