from models import *
def metrics(k):
 patch=A[k];N=np.maximum(B[k],0);model=N*core
 excess=patch[5,5]-bg[k]
 shiH=1-(patch[5,4]+patch[5,6])/(2*patch[5,5])
 shiV=1-(patch[4,5]+patch[6,5])/(2*patch[5,5])
 kgeo=geo[k]
 azi,ba,dist=g.inv(kgeo[1,1,1],kgeo[0,1,1],kgeo[1,1+di[k],1+dj[k]],kgeo[0,1+di[k],1+dj[k]])
 return dict(id=k,doy=int(day[k]),i=int(i[k]),j=int(j[k]),row=int(i[k]%16),mirror=int(side[k]),km=km[k],lat=lat[k],lon=lon[k],sensorZen=zen[k],moonZen=moon[k]/100,
   raw=patch[5,5],bg=bg[k],scale=noise[k],excess=excess,z=z[k],neighbor=zn[k],ratio=ratio[k],n3=int(support[k]),dr=int(di[k]),dc=int(dj[k]),bearing=azi%360,meters=dist,
   centerPosShare=excess/model.sum() if model.sum()>0 else -1,SHI_h=shiH,SHI_v=shiV)
def rounding(d):
 return {k:round(v,6)if isinstance(v,float)else v for k,v in d.items()}
def summarize():
 lights=[T]+list(np.where(peak)[0][np.argsort(km[peak])])
 write('peers',[rounding(metrics(k))for k in [T]+[k for k in lights[1:] if off[k]or day[k]==66]])
 conditions={'all_18':peak,'atNight':peak&~offnight,'contrastAll':peak&contrast,'contrastNight':peak&contrast&~offnight,
    'moon_below_horizon':peak&contrast&dark,'dark_interior':peak&contrast&internal&sim&dark,'matched':off,
    'sameNight':held,'otherNight':train,'similarZen':off&(abs(zen-zen[T])<10),'sameDetector':off&(i%16==9),
    'matched_close':off&(km<=250),'tight':off&(c>c[T]/2)&(c<c[T]*2)&(z<16)&(z>=10),
    'randomPixel':plain,'darkRandom':plain&(moon>10000),'row_and_mirror':same,'sameColRow':samecol,
    'sameColRowSameMirror':samecol&(side==0),'sameColRowSameMirrorDark':samecol&(side==0)&(moon>10000),'sameColRowMirrorNight':samecol&(side==0)&~offnight}
 results=[]
 for name,u in conditions.items():
  results.append(rounding(dict(name=name,n=sum(u),centerMax=max(z[u]),centerAbove=sum(u&(z>=z[T])),highNeighbor=sum(u&(zn>=zn[T])),highRatio=(sum(u&(ratio>=ratio[T])) if (u&peak).any() else ''),
      axial=sum(u&(di*dj==0)),vertical=sum(u&(dj==0)),plusRow=sum(u&(di==1)&(dj==0)),strongPlusRow=sum(u&(di==1)&(dj==0)&(zn>=zn[T])),
      medNeighbor=np.median(zn[u]),medRatio=(np.median(ratio[u]) if (u&peak).any() else ''))))
 write('groups',results)
 out=[]
 for d in np.unique(day):
  nearest=(kind=='near')&(day==d)&(km<=1)
  k=np.where(nearest)[0][km[nearest].argmin()]
  ids=nearest&(km<=1)&(q==0)&(gflag==0)
  maxik=np.where(ids)[0][z[ids].argmax()]
  out.append(rounding(dict(day=int(d),count=sum(ids),nearestM=km[k]*1000,signal=A[k,5,5],background=bg[k],madscale=noise[k],z=z[k],neighborMax=zn[k],maxZ1km=max(z[ids]),maxSignal1km=A[maxik,5,5],sensorZen=zen[k],moonZen=moon[k]/100,scanFlag=int(sq[k]),validAround=int(valid[k]))))
 write('revisit',out)
 # Analyze sensitivity to alternate background estimates and moment thresholds.
 colors=[]
 for name,patch in [('outer',ring),('outermost',maxd>3),('inner',(maxd>1)&(maxd<=4)),('allbutnine',maxd>1),('sameRow',(rr==1)&(abs(cc)>1))]:
  q0=a[patch];mu=np.median(q0);scale=1.4826*np.median(abs(q0-mu))
  colors.append(rounding(dict(rule=name,n=len(q0),baseline=mu,s=scale,center=(a[5,5]-mu)/scale,adjacent=(a[6,5]-mu)/scale,ratio=(a[6,5]-mu)/(a[5,5]-mu))))
 write('background',colors)
 out=[]
 for width in (1,2):
  Y,X=geo[T]
  for th in (0,1,2,3,4):
   w=np.where((maxd<=width)&(B[T]>th*noise[T]),B[T],0)
   W=w.sum()
   pts=np.stack((rr.ravel(),cc.ravel()),axis=1)
   mean=w.ravel()@pts/W
   cov=((pts-mean).T*w.ravel())@(pts-mean)/W
   l,U=np.linalg.eigh(cov)
   vec=U[:,-1];azimuth=[]
   for vi,vj in ((2,1),(1,2)):
    angle,_,L=g.inv(X[1,1],Y[1,1],X[vi,vj],Y[vi,vj])
    azimuth.append(L*np.array([np.sin(np.radians(angle)),np.cos(np.radians(angle))]))
   E,N=vec@np.array(azimuth)
   out.append(rounding(dict(kernel=2*width+1,threshold=th,n=(w>0).sum(),centerShare=w[5,5]/W,centerRow=mean[0],centerCol=mean[1],majorSD=np.sqrt(l[1]),minorSD=np.sqrt(max(l[0],0)),axisDeg=np.degrees(np.arctan2(E,N))%180)))
 write('moments',out)
 np.savetxt('target.csv',a,fmt='%.8f',delimiter=',')
 assert sum(off)==355 and sum(held)==75 and qtarget.sum()==3 and int(i[T]%16)==9
 assert (geo[T,0,1,1],geo[T,1,1,1])==(lat[T],lon[T])
 assert np.all(A[qtarget]==A[T]) and int(side[T])==0 and visible[T] and (max(z[(kind=='near')&offnight&(km<=1)])<2)
 assert np.allclose(a[5:7,5],[.98939135,.5477665],atol=.00005)
 assert np.allclose((metrics(T)['meters'],metrics(T)['bearing']),(754.40925,188.57351),atol=.001)
if __name__=='__main__':summarize()
