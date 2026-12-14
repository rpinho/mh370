from visual import *
def check(shift):
 D=dict(np.load('display.npz'));a,o,_,_=geometry()
 x,y,t,r=layout(shift=shift);pos=view(D,x.ravel(),y.ravel()).any(1).reshape(x.shape)
 b,n=label(~pos,structure=np.ones((3,3)))
 ext=np.unique(np.r_[b[[0,-1]].ravel(),b[:,[0,-1]].ravel()]);exterior=np.isin(b,ext)
 p=np.stack([x*96,y*112],-1)
 tree=cKDTree(p[pos]);i,j=np.where(~pos);d=tree.query(p[i,j])[0]
 inside0=~exterior[i,j];mask=(d>1)&(inside0|~inside(o,x[i,j],y[i,j]))
 ix,jx=i[mask],j[mask];u=x[ix,jx];v=y[ix,jx]
 keep=np.ones(len(u),bool);dist=np.full_like(u,9999.)
 for z in range(4):
  L,T,dx,dy,w,h=D['ref'+str(z)]
  for ns in range(0,len(u),256):
   loc=np.arange(ns,min(ns+256,len(u)));loc=loc[keep[loc]]
   if not len(loc):continue
   x1=u[loc,None];y1=v[loc,None]
   a,b=np.meshgrid(np.arange(-36,37),np.arange(-32,33))
   I=np.floor((T-y1)/dy).astype(int)+a.ravel();J=np.floor((x1-L)/dx).astype(int)+b.ravel()
   good=(I>=0)&(I<h)&(J>=0)&(J<w)
   zpos=np.zeros_like(good);zpos[good]=((D['mask'+str(z)][I[good],J[good]//8]>>(7-J[good]%8))&1)>0
   xx=L+(J+.5)*dx;yy=T-(I+.5)*dy
   # lower bound meridian and longitudinal components for points within 1 km
   zpos&=((xx-x1)*84)**2+((yy-y1)*109)**2<1.1**2
   q,p=np.where(zpos)
   dd=g.inv(x1[q,0],y1[q,0],xx[q,p],yy[q,p])[2]
   np.minimum.at(dist,loc[q],dd)
   keep=dist>1000
 print('internal checks',[(u[k],v[k],dist[k],r[jx[k]],inside(o,u[k],v[k]))for k in np.flatnonzero(inside0[mask])])
 print('screen,actual,internal at 1km,closest exterior',shift,len(u),sum(keep),sum(inside0[mask]&keep),abs(r[jx[keep]]).min())
 k=np.where(keep)[0][np.argmin(abs(r[jx[keep]]))]
 print('nearest',u[k],v[k],r[jx[k]],dist[k])
if __name__=='__main__':check(0);check(.5)
