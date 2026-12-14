from check import *
rng=np.random.default_rng(770)
for bind in (0,1):
 ref=a[f'ref{bind}'];lx,ty,dx,dy=z['ref'][:4]
 west,north,sx,sy,w,h=ref
 cols=int(np.ceil(w/512))
 groups={int(k):[] for k in np.unique(z['ids'])}
 ij={(int(x),int(y)):int(c) for x,y,c in zip(z['j'],z['i'],z['ids'])}
 for key,v in a.items():
  if not key.startswith(f't{bind}_'):continue
  tyid,txid=divmod(int(key.split('_')[1]),cols)
  pixels=decode(v)
  X=np.floor((west+(txid*512+np.arange(512)+.5)*sx-lx)/dx).astype(int)
  Y=np.floor((ty-north+(tyid*512+np.arange(512)+.5)*sy)/dy).astype(int)
  for (x,y),c in ij.items():
   if X[0]<=x<=X[-1] and Y[0]<=y<=Y[-1]:
    groups[c].append(pixels[np.ix_(Y==y,X==x)].flatten())
  for k in [0,len(v)//2,-2]:
   bad=v.copy();bad[k]^=8
   try:decode(bad)
   except (AssertionError,zlib.error):continue
   raise AssertionError('unchecked corruption')
 for g,parts in groups.items():
  p=np.concatenate(parts)
  match=next(r for r in rows if r['group']==g and r['layer']==['AUV','DT'][bind])
  assert len(p)==match['n'] and (p==0).sum()==match['zeros'] and (p==255).sum()==match['sat']
for k in range(2048):
 ref=[*rng.uniform(-.01,.01,2),*rng.uniform(.0009,.0011,2)]
 fine=[*rng.uniform(-.01,.01,2),*rng.uniform(.00004,.00006,2)]
 x,y=parents([1],[1],ref,fine)
 for a0,b0,D,d,ids in zip(ref,fine,ref[2:],fine[2:],[x,y]):
  s=1 if ids is x else -1
  mid=a0+s*1.5*D;ix=round(s*(mid-b0)/d)
  j=np.arange(ix-32,ix+33)
  true=j[np.floor(s*(b0+s*(j+.5)*d-a0)/D)==1]
  assert np.array_equal(true,np.unique(ids))
 p=rng.integers(1,255,len(x));q=rng.integers(len(x));p[q]=0
 assert np.where(p==0)[0].tolist()==[q]
print('Independent tile counts, corruptions and 2048 synthetic grids passed.')
