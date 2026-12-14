from blank import *
from layout import parents
import zlib,struct
z=dict(np.load('blank.npz'))
a=dict(np.load('tiles.npz'))
def decode(v):
 b=v.tobytes()
 assert int.from_bytes(b[:4],'little')==len(b)-8 and b[-8:-4]==b[-4:]
 return np.frombuffer(zlib.decompress(b[4:-4]),np.uint8).reshape(512,512)
rows=[]
for i in range(2):
 ref=a['ref'+str(i)]
 tiles={int(k.split('_')[-1]):decode(v) for k,v in a.items() if k.startswith(f't{i}_')}
 for group in np.unique(z['ids']):
  m=z['ids']==group
  x,y=parents(z['j'][m],z['i'][m],z['ref'],ref)
  b=(y//512)*int(np.ceil(ref[4]/512))+x//512
  val=np.zeros_like(x)
  for j in np.unique(b):
   q=b==j;val[q]=tiles[j][y[q]%512,x[q]%512]
  row=dict(layer=['AUV','DT'][i],group=group,n=len(x),zeros=sum(val==0),sat=sum(val==255),lo=min(val),hi=max(val));print(row);rows.append(row)
write('counts',rows)
