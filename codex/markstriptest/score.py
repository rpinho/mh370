from foot import *
import os,sys
here=Path.cwd()
os.chdir('../../markgrid/src')
sys.path.insert(0,str(Path.cwd()))
import rank as r
import grid as g
os.chdir(here)
L=dict(np.load(Path(__file__).resolve().parent/"layers.npz"))
B={'optimized':g.B,'short':np.load('../../markflowpath/src/45_75.npy'),'long':np.load('../../markflowpath/src/45_90.npy')}
sites=[(63,15),(39,8),(43,8),(61,14)]
labels=['N','S','M','old']
dist=[]
for i,j in sites:
 y,x=r.center(i,j)
 dist.append(r.wgs.inv(np.full(g.x.size,x),np.full(g.x.size,y),g.x.ravel(),g.y.ravel())[2].reshape(g.x.shape)/1000)
def assess():
 rows=[];top=[];pair=[]
 for label,b in B.items():
  ref=g.score(g.A,b)[1]
  for nm in ['fill','cut','strip','intersect','union','nomos','outside','off','add','trace-3','trace3','trace10','trace20']+[t+suffix for suffix in ['_norecent','_corr','_corrAB'] for t in ['fill','cut','strip','off','outside']]:
   for kind,like in [('base',g.L),('uniform',np.ones_like(g.L))]:
    pre,post,pdet,q=g.score(g.A,b,like=like,P=L[nm])
    if kind=='base' and nm=='fill':assert abs(ref-post).max()<1e-7
    blocks=g.blocks(post)
    order=r.top(blocks)
    i,j=order[0]
    ranks=[int((blocks>blocks[t]).sum()+1)for t in sites]
    reg=[post[d<=100].sum()for d in dist]
    rows.append([label,nm,kind,pdet,q,i,j,*r.center(i,j),blocks[i,j],*ranks,*[blocks[t]for t in sites],*reg,abs(post-ref).sum()/2])
    for rank,(pi,pj)in enumerate(order):
     top.append([label,nm,kind,rank+1,pi,pj,*r.center(pi,pj),blocks[pi,pj]])
  for alt in ['strip','cut','outside','trace3','trace10','nomos','off']:
   pre=g.score(g.A,b)[0]
   x,y=[g.blocks(pre*(1-L[nm])).ravel()for nm in ('fill',alt)]
   lead=x.argmax();slope=y-x
   ds=slope-slope[lead]
   ratios=np.divide(x[lead]-x,ds,out=np.full_like(ds,np.inf),where=ds>0)
   kth=ratios.argmin();u=ratios[kth]
   if u<1:
    assert (x+(u-1e-8)*slope).argmax()==lead and (x+(u+1e-8)*slope).argmax()==kth
    pair.append([label,alt,u,*r.center(*np.unravel_index(kth,(86,22)))])
   else:pair.append([label,alt,'none','',''])
 write('rank','prior mask transport detect frac_glide i j lat lon peak '+' '.join(key+t for key in ['rank_','mass_','region_']for t in labels)+' tv',rows)
 write('top','prior mask transport rank i j lat lon peak',top)
 write('change','prior alt min_mix lat lon',pair)
if __name__=='__main__':assess()
