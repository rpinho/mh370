"""Only compare overview support. No inference from individual shades."""
from sample import *
def main():
 rows=[]
 with np.load('context.npz') as allz:
  for name,x,y in points():
   r=raster(1,3);j,k=r.xy(x,y)
   ix,iy=j+np.arange(-285,286),k+np.arange(-285,286)
   X,Y=offsets(r,x,y,ix,iy);R=np.hypot(X,Y[:,None]);lon=r.left+(ix+.5)*r.dx;lat=r.top-(iy+.5)*r.dy
   total=np.zeros(R.shape,dtype='u1')
   dt=None
   for i in (0,1,2,3):
    a=raster(i,3);b,c=a.xy(x,y);jj,kk=a.xy(lon,lat);jj=jj-b+285;kk=kk-c+285
    q=(jj>=0)&(jj<571);t=(kk>=0)&(kk<571)
    z=allz[name+str(i)][np.ix_(kk[t],jj[q])]
    exists=(z>0)&(z<256)
    total[np.ix_(t,q)]+=exists
    if i==1:dt=exists
   row=dict(name=name)
   for meters in (1000,5000):
    zone=R<=meters
    row[f'DT{meters}']=round(dt[zone].mean(),6)
    row[f'any{meters}']=round((total[zone]>0).mean(),6)
    row[f'multi{meters}']=round((total[zone]>1).mean(),6)
   rows.append(row)
 save('fusion',rows)
if __name__=='__main__':main()
