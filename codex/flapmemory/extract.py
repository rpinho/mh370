from pathlib import Path
import sys
sys.path.insert(0,'../../flapwet/src')
from wet import *
from pack import parse as decode
import collections
def data():
 os.chdir(P)
 table,samples=parse();sites=cc.resolve();os.chdir(here)
 h=samples[:,0];x=samples[:,1:]
 ids=np.repeat([k['id']for k in table],[k['stop']-k['begin']for k in table])
 loss=np.repeat([k['loss']if k['loss']>0 and k['loss']!=k['end']else np.inf for k in table],[k['stop']-k['begin']for k in table])
 mask=decode('u201409',Path('../../flapnative/validated/u201409').read_bytes())[1][0]==-32768
 out=[]
 for name,center in [('R',[55.53,-21.12]),('M',[57.55,-20.28])]:
  line=sites['Reunion' if name=='R'else 'Mauritius'];polygon=sh.Polygon(line)
  cand=np.flatnonzero((cc.d_geo(x,np.tile(center,(len(x),1)))<=100)&(np.arange(len(x))>=4)&(np.arange(len(x))+1<len(x)))
  cand=cand[dry(mask,x[cand],.1)]
  keep=(ids[cand-2]==ids[cand+1])&(h[cand+1]-h[cand-2]==18)
  seg=sh.linestrings(np.stack([x[cand],x[cand+1]],1))
  keep&=~sh.intersects(polygon,seg)
  distances=np.minimum(cc.distance(x[cand],line),cc.distance(x[cand+1],line))
  for a,d in zip(cand[keep & (distances>1)],distances[keep & (distances>1)]):
   wet=0
   for j in range(1,5):
    if h[a]-h[a-j]!=6*j or ids[a-j]!=ids[a]:break
    if not dry(mask,x[a-j:a-j+1],.1)[0]:wet=j;break
   out.append([name,ids[a],int(h[a]),float(d),int(h[a]>=loss[a]+24),wet,*x[a-4:a+2].ravel()])
 idsR={r[1] for r in out if r[0]=='R'}
 keep=[r for r in out if r[0]=='R'or r[1]not in idsR]
 print('excluded',len(out)-len(keep),'rows',flush=True)
 for s in ['R','M']:
  sel=[r for r in keep if r[0]==s]
  print(s,len(sel),len(set(r[1] for r in sel)),collections.Counter(r[5]for r in sel))
 save('starts','island id hour clearance lost lag '+' '.join(f'x{i} y{i}'for i in range(6)),keep)
if __name__=='__main__':data()
