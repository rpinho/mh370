from statistics import median
import numpy as np
import csv
def run():
 y=np.load('black.npz')
 v=y['x'].astype(float)
 d=y['meta']
 for seq in np.unique(d[:,4]):
  for h in (0,1):
   z=np.where((d[:,4]==seq)&(d[:,3]==h))[0]
   v[z]-=np.quantile(v[z],.5,axis=0)
 # Classify high-SNR AV maxima via independent 3x3-connected line summary and lag sense.
 for ix in [0,1]:
  a=y['x'][:,ix].astype(float)
  use=(a.min(axis=(2,3))>0)&(a.max(axis=(2,3))<16383)
  x=v[:,ix,:]
  z=x[use];w=z.mean(1)
  k=np.argmax(w,axis=1)
  strong=[];both=[];f=[]
  for l in np.where((k>=3)&(k<=12)&(w.max(1)>=80))[0]:
   b=int(k[l])
   def S(u):
    v1=list(u[:b-2])+list(u[b+3:])
    m=median(v1)
    return u[b]-m,1.4826*median(abs(v-m)for v in v1),.5*(u[b-1]+u[b+1])-m
   c,s,F=S(w[l])
   if not (s>0 and c>=100 and c>=20*s):continue
   strong.append(l)
   if all(q>=.25*c and q>=5*p for q,p,_ in map(S,z[l])):
    both.append(l)
    f.append(F/c)
  rows=[r for r in csv.DictReader(open('black.csv')) if (r['method'],r['view'],r['group'],r['channel'],r['flux'])==('bias',['BB','SV'][ix],'all','mean','bright')]
  assert int(rows[0]['n'])==len(strong)
  if both:assert len(both)==int(rows[1]['n']) and abs(min(f)-float(rows[1]['minF']))<1e-9
  else:assert len(rows)==1
  print('sector strong both',ix,len(strong),len(both))
  for cap in (20,100):
   a0,a1=np.clip(z.transpose(1,0,2),-cap,cap)
   print('aligned covariance by lag -2..2',ix,cap,[round(float(np.corrcoef(a0[:,2:14].ravel(),a1[:,2+j:14+j].ravel())[0,1]),5)for j in range(-2,3)])
if __name__=='__main__':run()
