import sys,numpy as np,pymupdf as pdf
# Render entire page at high resolution. Use physical tick locations and a RGB
# dictionary found along the center of the filled color strip. No palette IDs.
doc=pdf.open('../../flapwest/raw/part1e.pdf')
p=doc[23]
z=5
pix=p.get_pixmap(matrix=pdf.Matrix(z,z),alpha=False)
A=np.frombuffer(pix.samples,dtype='u1').reshape(pix.height,pix.width,3)
def tex(x,y):
 return A[int((366.27249+(y+.5)*241.10007/450)*z),int((56.96761+(x+.5)*481.84338/900)*z)]
colors=[]
for x in range(642,823):
 c=tuple(tex(x,413))
 if c not in colors:colors.append(c)
assert len(colors)==64,len(colors)
rank=[]
for y in np.linspace(39+317/96,356-317/96,48):
 for x in np.linspace(617,870,22):
  rank.append(colors.index(tuple(tex(x,y))))
sys.stdout.buffer.write(bytes(rank))
