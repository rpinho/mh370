from method import *
import sys
def obtain(u,v,m,angle):
 i=np.where((v%100==0)&(abs(v)<=max(v)-950))[0];j=np.where((u%25==0)&(abs(u)<=max(u)-850))[0]
 V,U=np.meshgrid(v[i],u[j],indexing='ij')
 dx,dy=abs(U*np.cos(np.radians(angle))-V*np.sin(np.radians(angle))),abs(U*np.sin(np.radians(angle))+V*np.cos(np.radians(angle)))
 seen=(dx<=(8960 if angle else 8850))&(dy<=3900)
 blank=occupied(m,i,j)
 good=~seen&~blank
 return i,j,U,V,good
def scan(angle):
 if angle==0:test()
 u,v,m=grid(angle)
 i,j,U,V,good=obtain(u,v,m,angle)
 base=score(m,[len(v)//2],[len(u)//2])[0,0]
 if angle==0:
  print('reference',base)
  assert np.allclose(base[0],[4.0040335,4.0326502,18.3158601,11.2838899])
  assert not np.any((m==0)&((abs(u[None,:])>400)|(abs(v[:,None])>600)))
 else:
  base=np.load('benchmark.npy')
 if angle==0:np.save('benchmark.npy',base)
 rng=np.random.default_rng(13745)
 random=rng.choice(good.sum(),4096,replace=False)
 bins=(U[good]//2000)*100+V[good]//2000
 print(angle,'n total',good.size,'eligible',good.sum(),'distinct 2km cells',len(np.unique(bins)))
 for model in (['mean','median','first','last']if angle==0 else ['mean']):
  opts={'median':dict(model='median'),'first':dict(lo=25,hi=150),'last':dict(lo=150,hi=300)}.get(model,{})
  ref=base if not opts else score(m,[len(v)//2],[len(u)//2],**opts)[0,0]
  A=score(m,i,j,**opts)[good]
  match,val=qmatch(A,ref)
  print('model',model,'primary,secondary,strict',match.sum(0),'random',match[random].sum(0),'2km',np.array([len(np.unique(bins[ok]))for ok in match.T]),'maximum',val.max().round(4),flush=True)
  same=V[good]%1700==0
  print('strips n',same.sum(),'hits',match[same].sum(0))
  if angle==0 and model=='mean':
   print('rank quantile',np.percentile(val,[25,50,90,95,99,99.9,100]).round(4));np.savez_compressed('candidates.npz',u=U[good],v=V[good],a=A,ref=ref)
  rows=[]
  winner=np.where(match[:,0])[0];order=winner[np.argsort(-val[winner])]
  for k in order:
   rows.append([int(U[good][k]),int(V[good][k]),round(float(val[k]),5),int(match[k,2]),*A[k,0].round(3)])
  save('results'+str(angle)+model,rows,'u v score strict nw1 nw2 se1 se2')
  if angle==0 and model=='mean':
   for w in [375,550,645,695,795,845,995,1500]:
    a=-5*int((w+5)//10);opts=dict(shifts=(a,w+a))
    R0=score(m,[len(v)//2],[len(u)//2],**opts)[0,0]
    M=score(m,i,j,**opts)[good]
    print('width',w,'target',np.min(qmatch(R0,ref)[1]).round(4),'hits vs 745 m reference',qmatch(M,ref)[0].sum(0))
if __name__=='__main__':scan(int(sys.argv[1]))
