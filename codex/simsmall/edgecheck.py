from groups import *
def run():
 raw=read('components')
 for shift in (0,.5):
  runs,first,last,stats=make(shift)
  # A candidate interior group may graze a diagonal boundary without hitting either end of its row
  x0,y=locate(runs[:,0],0,shift)
  a=np.ceil((contours(y,0,0,'hermite',18240)-L)/dx-.5-shift).astype(int)
  b=np.floor((contours(y,0,0,'hermite',18560)-L)/dx-.5-shift).astype(int)
  runs[:,3]|=((runs[:,1]-a<5)|(b-runs[:,2]<5))
  for eight in [1,0]:
   z=[metrics(c,shift)for c in components(runs,first,last,eight)if (c[:,2]-c[:,1]+1).sum()>=25]
   selected=[q for q in z if q['rpeak']>=120 and q['area']>=.05]
   old=[q for q in raw if float(q['shift'])==shift and int(q['eight'])==eight]
   assert sorted([(round(q['x'],7),round(q['y'],7))for q in selected])==sorted([(float(q['x']),float(q['y']))for q in old])
   print('five-pixel margin',shift,eight,len(selected),'unchanged')
if __name__=='__main__':run()
