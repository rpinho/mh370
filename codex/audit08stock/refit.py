from route import *
if __name__=='__main__':
 output=[]
 for mode in opts:
  for j,r in enumerate(passed):
   tr,tm,n,ok=fit(r,mode,4)
   assert ok
   output.append(dict(id=j,mode=mode,steer=tr,turn=tm,n=n))
  print(mode,'done',flush=True)
 wr('refits',output)
