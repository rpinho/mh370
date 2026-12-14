from study import *
from collections import deque
import csv
def fill(blank,y,x):
 if not blank[y,x]:return set()
 frontier=deque([(y,x)]);seen={(y,x)}
 while frontier:
    i,j=frontier.popleft()
    assert 0<i<blank.shape[0]-1 and 0<j<blank.shape[1]-1
    for r,c in ((i,j+1),(i,j-1),(i+1,j),(i-1,j)):
        if blank[r,c] and (r,c)not in seen:
            seen.add((r,c));frontier.append((r,c))
 return seen
def check():
    g=Raster('gp')
    sites=list(csv.DictReader(Path('centroids.csv').read_text().splitlines()))
    data=json.loads(Path('summary.txt').read_text().split('\n',2)[2])
    rng=np.random.default_rng(3907)
    for _ in range(4096):
        n=rng.integers(1,11);t=np.zeros((17,17),bool);t[2:n+2,2:n+2]=True
        assert len(fill(t,2,2))==n*n and not fill(t,15,15)
    # Fixed C7 test of mask agreement. Native centroid can fall off a concave island.
    for d,ll in zip(data,sites,strict=True):
        lat,lon=float(ll['latitude']),float(ll['longitude'])
        r,c=g.index(lon,lat)
        a=g.window(r,c,150); mask=a==0
        assert mask[150,150]
        coords=np.array(sorted(fill(mask,150,150)))
        assert coords.shape==(d['native'],2)
        pred=g.lonlat(r+coords[:,0].mean()-150,c+coords[:,1].mean()-150)
        assert dist(pred,(lon,lat))<.00001
        vals=[]
        for j in range(3):
            H=Raster('tiles'+str(j))
            x,y=g.lonlat(r+coords[:,0]-150,c+coords[:,1]-150)
            for east,north in [(0,0),(-.5,-.5),(.5,-.5),(-.5,.5),(.5,.5)]:
                u,v=H.index(x+east*g.a,y+north*g.e)
                z=np.array([H.block(i//512,b//512)[i%512,b%512]for i,b in zip(u,v)])
                assert not np.any((z!=0)&(z!=256))
            vals.append(sorted(set(map(int,z))))
        print(d['id'],len(coords),vals)
    assert [t['id']for t in data if t['models'][0][0]<0]==[6,9]
    assert sum(d['native']for d in data)==30378
if __name__=='__main__':check()
