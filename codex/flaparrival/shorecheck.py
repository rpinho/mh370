from coast import *
import sys
sys.path.insert(0,'../../flapwest/src')
import west
out=[]
for p in sorted(Path('../west').glob('*.npz')):
 a=np.load(p)['west'];d,j,x,y=a.astype('f8').T
 j=j.astype(int)
 land=west.on_land(x,y,mode='all')
 for mode in ['mainland','all']:
  for radius in [10,50,100]:
   near=west.within(x,y,radius,mode)
   for wet in [0,1]:
    q=near if not wet else near&~land
    hit=np.full(9*2048,np.inf)
    np.minimum.at(hit,j[q],d[q]*.25)
    for day in [90,180,270,300]:
     for group,k in enumerate((hit<=day).reshape(9,2048).sum(1)):
      out.append([p.stem,mode,radius,day,wet,group,k])
 print(p.stem,len(a),land.sum(),flush=True)
save('shorecheck','case mode km day wet group hit',out)
