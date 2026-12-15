from raster import *
coords={'A':(92.69278,-34.81045),'B':(92.70389,-34.81773)}
def idx(r,x,y):
 j,k=r.xy(x,y)
 if not (0<=j<r.w and 0<=k<r.h):return None
 return (k//512)*r.cols+j//512
if __name__=='__main__':
 for i in range(4):
  r=Raster(i,0)
  print(i,r.dx,r.dy,r.left,r.top)
  for k,(x,y) in coords.items():
   b=idx(r,x,y)
   if b is not None:
    print(k,b,'offset',r.p[324][b],'size',r.p[325][b])
    print(np.array([r.p[325][b+j*r.cols-2:b+j*r.cols+3] for j in range(-2,3)]))
