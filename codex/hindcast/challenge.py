import winds2,trajectory as model
from controls import *
def other(v):
 return re.sub(r'^(\[\d+\])\[0\](\[\d+\])',r'\1\2',winds2.file(v),flags=re.M)
def test():
 model.file=other
 second=model.make()[1]
 p=np.array([(float(r['lon']),float(r['lat'])) for r in ct])
 fs=np.round(np.arange(0,.03001,.001),4)
 f=np.tile(fs,len(p));xy=np.repeat(p,len(fs),axis=0)
 ix=next(i for i,r in enumerate(obs) if r['id']=='PHR4_19')
 with open('wind_test.csv','w') as out:
  wr=csv.writer(out)
  wr.writerow('wind name windage lon lat PHR4_19_km nearest_best_km nearest_all_km frame4_edge_km'.split())
  for name,wnd in [('R1',model.w),('R2',second)]:
   model.w=wnd
   q=run(xy,f);edge=inside(q)[:,3]
   ds=dist(q[:,None,:],coords[None,:,:])
   for label,r in zip(np.repeat([a['name'] for a in ct],len(fs)),np.column_stack((f,q,ds[:,ix],ds[:,level==5].min(axis=1),ds.min(axis=1),edge))):
    wr.writerow([name,label,*r.round(6)])
   for t in [362,364,366]:
    sel=f==.012
    back=run(coords[[ix]],np.array([.012]),t,start)
    b=run(p,np.full(len(p),.012),start,t)
    print(name,t,back,'back km',dist(back,p)[0],'forward km',dist(b,coords[ix])[0])
   # treat group 2-5 as one block, and each 1km component equally
   rr=coords[(sc==4)&(level==5)]
   src=run(rr,np.full(len(rr),.012),end,start)
   for tag,z in [('all',src),('omit2-5',src[4:]),('omit18-19',np.delete(src,[5,6],axis=0)),('omit26-27',src[:7])]:
    mid=np.median(z,axis=0);d=dist(p,mid)
    print(name,tag,mid,ct[d.argmin()]['name'],d.min(),'known wreck',d[9])
if __name__=='__main__':test()
