"""Frozen linear cross-shore forecast errors at the orientation of nearest original shoreline point."""
from report import *
def main():
 m=scores();h=read('zalt');sh=shores()
 output=[]
 for k,s in enumerate(sh.values()):
  for i in np.unique(m['id']):
   j=np.flatnonzero((m['island']==k)&(m['id']==i)&(m['coast_km']<50))
   if not len(j):continue
   t,p,*_=h[i];a=np.searchsorted(t,m['hour'][j])
   b=s.project(p)/1000
   q=b[a]
   pts=sp.points(q*1000)
   segments=sp.shortest_line(pts,s.poly.exterior)
   end=sp.get_coordinates(sp.get_point(segments,1))/1000
   r=q-end;d=np.linalg.norm(r,axis=1)
   assert np.max(abs(d-m['coast_km'][j]))<1e-5
   unit=r/d[:,None]
   def cross(v):return np.sum(v*unit,axis=1)
   for hr in [3,6,12,24]:
    obs=cross(b[a+hr]-q);recent=cross(q-b[a-6])*hr/6;gap=cross(b[a-6]-b[a-12])*hr/6
    for ix,idx in enumerate(j):
     output.append([int(i),int(m['hour'][idx]),int(m['flag'][idx]),hr,d[ix],obs[ix],recent[ix]-obs[ix],gap[ix]-obs[ix]])
 a=np.array(output);assert len(a)==630*4
 with open('normal.csv','w') as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['box','status','horizon','id','origins','still_abs','recent_abs','gap_abs','recent_bias','gap_bias','recent_dir','gap_dir'])
  for box,mask in [('0-50',a[:,4]<50),('0-25',a[:,4]<25),('25-50',a[:,4]>=25)]:
   for st in [0,1]:
    for hr in [3,6,12,24]:
     x=a[mask&(a[:,2]==st)&(a[:,3]==hr)]
     if not len(x):continue
     rows=[]
     head=[box,'attached'if st else 'lost',hr]
     for i in np.unique(x[:,0]):
      y=x[x[:,0]==i,5:]
      z=np.column_stack([np.abs(y),y[:,1:],((y[:,1:]+y[:,:1])*y[:,:1]>0)])
      rows.append(z.mean(axis=0));w.writerow([*head,int(i),len(y),*roundr(rows[-1])])
     w.writerow([*head,'equal',len(x),*roundr(np.mean(rows,axis=0))])
if __name__=='__main__':main()
