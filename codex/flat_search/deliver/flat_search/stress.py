from challenge import *
def run():
 ds=np.load('relief.npz');f=[]
 for t in (5,4):
  for rank,row in enumerate(read('challenge'+str(t)),1):
   b=int(row['block']);x,y=float(row['lon']),float(row['lat']);a,c=xy(raster(1),b);sx,sy=scale(a,c,raster(1))
   tile0=ds[str(b)];X=tile0[0]-(x-a)*sx;Y=tile0[1]-(y-c)*sy;h=tile0[2:]
   R=np.hypot(X,Y[:,None]);profile=dict(level=t,rank=rank,depth=round(-h[np.unravel_index(np.argmin(R),R.shape)],1))
   for r in [300,500,750]:
    if min(-X.min(),X.max(),-Y.min(),Y.max())<r:profile['relief'+str(r)]='';continue
    profile['relief'+str(r)]=round(np.ptp(h[R<=r]),1)
   sh=np.array([np.ptp(h[np.hypot(X-i,Y[:,None]-j)<=300]) for i in (-60,0,60) for j in (-60,0,60)])
   profile.update(minShift=round(np.min(sh),2),maxShift=round(np.max(sh),2),flatShifts=int(np.sum(sh<=10)))
   z,X,Y,p,free,az,offset=set0(b,int(row['row']),int(row['col']),t)
   r,g,s=signal(z,X,Y)
   for threshold in (3,4,5,6):
    locations=patches(r,g,X,Y,threshold)
    central=locations[np.linalg.norm(locations,axis=1)<=100]
    profile['free'+str(threshold)]=outside(central,az,offset).sum()
    profile['annulus'+str(threshold)]=np.sum(np.linalg.norm(locations,axis=1)<=300)-len(central)
   f.append(profile)
 save('stress',f)
if __name__=='__main__':run()
