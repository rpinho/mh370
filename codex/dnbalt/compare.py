import csv,numpy as np
def metrics(x,side=None):
 x=x.astype(float)
 if side:
  off=np.abs(np.arange(31)-15)
  x=x-np.median(x[:,:,(off>=3)&(off<=side)],axis=-1,keepdims=True)
 ring=np.max(abs(np.mgrid[-5:6,-5:6]),axis=0)>=3
 w=x[:,:,10:21][:,ring];bg=np.median(w,axis=1)
 scale=np.median(abs(w-bg[:,None]),axis=1)*1.4826
 z=x-bg[:,None,None];center=z[:,5,15];low=z[:,6,15];left=z[:,5,14];right=z[:,5,16];mean=(left+right)/2
 return np.stack([bg,scale,center,low,left,right,mean],axis=1)
def controls():
 rng=np.random.default_rng(437)
 z=rng.normal(360,.8,(4096,11,31))
 def score(x):
  b,s,c,l,q,w,m=metrics(x,15).T
  return (c>12)&(l>5)&(m< -2)
 a=z.copy();a[:,5,15]+=24;a[:,6,15]+=10;a[:,5,14]-=6;a[:,5,16]-=6
 assert score(a).all()and not score(z).any()and not score(np.roll(a,3,axis=2)).any()
 s=a.copy();s[:,5,14]+=10;s[:,5,16]+=10;assert not score(s).any()
 shuffle=rng.permuted(a,axis=2)
 print('4096 planted, blank and displaced and positive-flank recovered/rejected; shuffled acceptance',score(shuffle).sum())
def run():
 f=np.load('chips.npz')
 r=f['r'].astype(float)*1e9;x=f['x'].astype(float)
 rows=list(csv.DictReader(open('peers.csv')))
 assert np.array_equal(f['ids'],[int(p['id']) for p in rows])
 field=lambda k:np.array([float(a[k])for a in rows])
 ok=np.arange(len(rows))>0
 goodraw=(x<=4095).all(axis=(1,2))&(x>=0).all(axis=(1,2))
 mask=ok&(field('row')>=2)&(field('row')<=13)&(field('moonZen')>100)&(field('z')>8)&(field('z')<20)&(field('excess')>field('excess')[0]/4)&(field('excess')<field('excess')[0]*4)
 assert mask.sum()==355 and goodraw[mask].all()
 print('other peers',ok.sum(),'invalid raw',np.where(~goodraw)[0],'outside central 11x11 negative C2',np.count_nonzero(r<0))
 assert np.all(r[:,:,10:21]>=0)
 out=[]
 for name,v,side in [('raw',x,None),('C2',r,None),('row3to5',x,5),('row3to15',x,15),('rowC2',r,15),('pedMedian',x-f['ped'],None),('pedMean',x-f['ped2'],None),('correctedMedian',x-f['ped'],15),('correctedMean',x-f['ped2'],15)]:
  b,s,c,l,q,w,m=metrics(v,side).T
  if name=='C2':assert np.max(abs(c/s-field('z')))<.01
  with np.errstate(divide='ignore',invalid='ignore'):u=m/s;h=l/s;d=c/s;ratio=l/c
  print(name,'tgt bg, MAD*1.48, raw center lower left right, mean-flank z, ratio',np.round([b[0],s[0],c[0],l[0],q[0],w[0],u[0],ratio[0]],5))
  print('n usable, comparable norm deficit, abs deficit, separately left+right, strict mean, mean plus lower, both flanks negative')
  for label,sub in [('matched',mask),('same',mask&(field('doy')==66)),('broader',ok)]:
   t=sub&(goodraw if name not in ['C2','rowC2']else True)&(s>0)
   count=lambda a:np.count_nonzero(t&a)
   print(label,t.sum(),count(u<=u[0]+1e-8),count(m<=m[0]+1e-8),count((q<=q[0]+1e-8)&(w<=w[0]+1e-8)),count(u<u[0]-1e-8),count((u<=u[0]+1e-8)&(h>=h[0]-1e-8)),count((q<0)&(w<0)))
  for j in np.where(mask|~ok)[0]:
   out.append([name,int(f['ids'][j]),*np.round([b[j],s[j],c[j],l[j],q[j],w[j],u[j],ratio[j]],7)])
 with open('scores.csv','w')as fp:
  t=csv.writer(fp,lineterminator='\n');t.writerow(['method','id','median','scale','upperExcess','lowerExcess','leftExcess','rightExcess','meanFlankScaled','lowUpperRatio']);t.writerows(out)
if __name__=='__main__':controls();run()
