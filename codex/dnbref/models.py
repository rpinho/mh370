from analyze import *
from scipy.spatial.distance import cdist
core=maxd<=2
off=peak&internal&contrast&sim&(moon>10000)
train=off&offnight
held=off&~offnight
def norm(x):return np.sqrt((x*x).sum(axis=-1))
def bank(sig):
 # Nonnegative integrated Gaussian response. offsets in local detector pitch.
 pts=np.linspace(-.5,.5,21)
 off=np.array(np.meshgrid(pts,pts)).reshape(2,-1)
 def response(x,cen):
  return ndtr((x+.5-cen)/sig)-ndtr((x-.5-cen)/sig)
 m=response(rr[core],off[0,:,None])*response(cc[core],off[1,:,None])
 return m/norm(m)[:,None],off
def fit(x,m):
 score=np.maximum(x@m.T,0)
 k=score.argmax(axis=1);yp=score.max(axis=1)[:,None]*m[k]
 return norm(x-yp),k,yp
def templates():
 y=B[:,core]/noise[:,None]
 peers=np.where(off)[0]
 tr=np.where(train)[0]
 heldout=np.where(held)[0]
 x=y[[T]]
 groups=[('training',tr),('sameNight',heldout)]
 rows=[]
 for w in [.10,.15,.20,.25,.30,.35,.4,.5,.6,.8,1.]:
  m,d=bank(w)
  loss,k,yp=fit(x,m)
  out=dict(sigma=w,target_rss=round(loss[0]**2,5),target_row=d[0,k][0].round(3),target_col=d[1,k][0].round(3),center=yp[0,12].round(3),neighbor=yp[0,17].round(3))
  for lab,idx in groups:
   err,_,_=fit(y[idx],m)
   out[lab+'_N']=len(idx)
   out[lab+'_med_rss']=np.median(err**2).round(5)
   out[lab+'_better']=sum(err<loss)
  rows.append(out)
 w=min(rows,key=lambda r:r['training_med_rss'])['sigma']
 print('width scan',rows)
 write('widths',rows)
 m,d=bank(w)
 e,k,yp=fit(x,m)
 print('center-only RSS',norm(x[:,np.arange(25)!=12])**2,'best width',w,'target RSS',e**2,'offset',d[:,k[0]])
 print('model residuals',(x-yp).round(2))
 # Pure empirical templates. Compare center normalized residual distances for unseen points.
 shapes=y/y[:,12,None].clip(min=.001)
 ids=np.r_[T,heldout]
 dist=cdist(shapes[ids],shapes[tr])
 dist3=cdist(shapes[ids][:,maxd[core]<=1],shapes[tr][:,maxd[core]<=1])
 print('nearest empirical distances and same-night ranks',dist.min(axis=1)[0],sum(dist.min(axis=1)[1:]<dist.min(axis=1)[0]),dist3.min(axis=1)[0],sum(dist3.min(axis=1)[1:]<dist3.min(axis=1)[0]))
 nearest=tr[dist[0].argmin()]
 print('nearest',nearest,day[nearest],lat[nearest],lon[nearest],shapes[nearest].reshape(5,5).round(2),sep='\n')
 nearest=tr[dist3[0].argmin()]
 print('nearest 3',nearest,day[nearest],lat[nearest],lon[nearest],shapes[nearest].reshape(5,5).round(2),sep='\n')
 out=[]
 for h,index in enumerate(ids):
  p=tr[dist[h].argmin()]
  r=tr[dist3[h].argmin()]
  out.append(dict(center=index,match5=p,distance5=round(dist[h].min(),6),match3=r,distance3=round(dist3[h].min(),6)))
 write('nearest',out)
if __name__=='__main__':templates()
