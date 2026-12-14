from gaps import *
def run():
 records=[]
 for n,x,y in candidates():
  if n not in ['C3','C5','C6','C7','C8','C10']:continue
  L,T,dx,dy,v=get(x,y,1500 if n in ['C3','C5','C6','C8']else 750)[3]
  i,j=int((T-y)/dy),int((x-L)/dx)
  labels,num=label(v==0,np.ones((3,3)));k=labels[i,j]
  active=labels==k
  ii,jj=np.nonzero(active)
  ex,ny=xyoffset(y)
  ex*=dx/globals()['dx'];ny*=dy/globals()['dy']
  E=(jj-jj.mean())*ex;N=(ii.mean()-ii)*ny
  # northern-case fixed 45 deg survey frame, cross positive southeast
  along=(E+N)/np.sqrt(2);cross=(E-N)/np.sqrt(2)
  n0=(jj.mean(),ii.mean())
  counts=np.bincount(labels.ravel())
  info=[]
  for l in np.where(counts>200)[0]:
   if l in [0,k]:continue
   a,b=np.nonzero(labels==l)
   along0=((b-n0[0])*ex-(a-n0[1])*ny)/np.sqrt(2)
   cross0=((b-n0[0])*ex+(a-n0[1])*ny)/np.sqrt(2)
   delta=np.abs(along0.mean())
   dc=cross0.mean()
   overlap=(min(along0.max(),along.max())-max(along0.min(),along.min()))/np.ptp(along)
   if delta<200 and overlap>.5 and abs(dc)<1400:
    gap=(cross0.min()-cross.max())if dc>0 else (cross.min()-cross0.max())
    exterior=a.min()==0 or b.min()==0 or a.max()==v.shape[0]-1 or b.max()==v.shape[1]-1
    info.append([delta,dc,overlap,gap,exterior,counts[l],L+(b.mean()+.5)*dx,T-(a.mean()+.5)*dy])
  print(n,len(ii),np.round([np.ptp(along),np.ptp(cross)],1),info)
  for t in info:
   records.append(dict(n=n,dalong=t[0],dcross=t[1],overlap=t[2],gap=t[3],edge=t[4],size=t[5],x=t[6],y=t[7]))
 if records:save('pairs',records)
if __name__=='__main__':run()
