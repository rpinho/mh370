"""Confirm exact embedded JPEG bytes in reports, including the raw originals."""
from pathlib import Path
from pypdf import PdfReader
rows=[
 ('2-46',2,39,'2-5.jpeg'),('5-46',2,33,'5-33.jpeg'),('7-46',2,33,'7-33.jpeg'),
 ('8-46',2,36,'8-36.jpeg'),('u10',2,36,'u10-Image36.jpg'),
 ('u18',2,30,'u18-Image30.jpg'),('u18',2,31,'u18-Image31.jpg'),
 ('u18',2,36,'u18-Image36.jpg'),('u18',3,40,'u18-Image40.jpg')]
for pdf,pno,k,target in rows:
    pg=PdfReader('raw/'+pdf+'.pdf').pages[pno-1]
    im=next(x for x in pg.images if x.name=='Image%d.jpg'%k)
    assert im.indirect_reference.get_object().get_data()==(Path('raw')/target).read_bytes()
print('Verified all nine JPEG streams')
