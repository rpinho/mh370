import hashlib,numpy as np,csv
from PIL import Image
def write(file,rows):
 with open(file,'w')as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
im=np.asarray(Image.open("original.png").convert('RGB'),dtype=np.int16)
assert im.shape==(3368,2382,3)
rows=[]
for angle,yt,yb in [(301.61,547.902,425.759),(302.36,396.421,275.738)]:
 for i in range(im.shape[1]):
  km=((i+.5)/4-146.397)*9000/(482.658-146.397)
  if not 4950<km<6550: continue
  r,g,b=im[:,i].T
  y=841.92-(np.arange(len(b))+.5)/4
  mask=(b-r>60)&(b-g>60)&(y<=yt)&(y>=yb)
  if mask.any():rows.append(dict(angle=angle,km=round(km,3),med=round(80+100*(yt-np.median(y[mask]))/(yt-yb),4)))
write("raster.csv",rows)
assert hashlib.sha256(open("v21full.png",'rb').read()).hexdigest()=="f38ce65c2c39b5f7a6b766b6074a7e46f9dbf3fbcfde3e1d74dcc04a5a9414ae"
im=np.array(Image.open('v21full.png').convert('L'))
# Range ticks 0..6000 at 141..1382.5 px. -90 to -140 dB grid at 396.5 to 580.
rows=[]
for i in range(580,830):
 km=(i-141)*6000/1241.5
 y=np.where(im[380:610,i]<100)[0]+380
 if len(y):rows.append(dict(km=round(km,3),med=round(90+(np.median(y)-396.5)*50/183.5,4)))
write('rise.csv',rows)
