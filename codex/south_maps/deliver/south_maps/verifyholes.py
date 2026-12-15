from dense import *
from scipy.ndimage import label
def targets():
 for hole in csv.DictReader(open('holes.csv')):
  if not hole['name'].startswith('38.1'):continue
  yield hole['name'],float(hole['label_x']),float(hole['label_y'])
def run():
 r=raster(1);a=r.p[324].astype('int64');n=r.p[325].astype('int64')
 delta=np.cumsum(np.where(n<580,n+8,0));rows=[];blocks={}
 for name,x,y in targets():
  b=idx(r,x,y);off=a[b]-delta[b];start=int(off+704230000+.00029*(off-1430000000)-1020000)
  size=2400000;d=fetch(start,size);z,o,m=locate(recover(d),r,b);blocks[name]=z
  rows.append(dict(name=name,start=start,size=size,sha256=hashlib.sha256(d).hexdigest(),block=b,offset=o,markers=m,decoded=hashlib.sha256(z.tobytes()).hexdigest()))
 save('hole_ranges',rows);np.savez_compressed('hole_tiles.npz',**blocks)
def test():
 r=raster(1);s=raster(1,3);out=[]
 with np.load('hole_tiles.npz') as d:
  for name,x,y in targets():
   z=d[name];j,k=r.xy(x,y);j%=512;k%=512
   nb=z[max(k-20,0):k+21,max(j-20,0):j+21];old=next(a for a in points() if a[0]==name)
   cc,_=label(z==0,np.ones((3,3)))
   out.append(dict(name=name,singleComponent=int(np.sum(cc==cc[k,j])),lon=x,lat=y,metres=round(geo.inv(*old[1:],x,y)[2],2),native=int(z[k,j]),sample=nb.size,zeros=int(np.sum(nb==0))))
 save('hole_test',out)
if __name__=='__main__':
 if not Path('hole_tiles.npz').exists():run()
 test()
