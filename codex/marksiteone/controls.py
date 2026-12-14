from audit import *
from scipy.ndimage import binary_erosion
import json,shapely as sh
from shapely.geometry import shape
from itertools import product
np.set_printoptions(precision=3,suppress=True)
rng=np.random.default_rng(6290926)
K=5000
grid=np.load('blocks.npy').astype(float)
assert grid.shape==(2,5,5,2)
assert np.allclose(grid[:,2,2],[[93.43317,-34.65942],[94.01051,-34.19192]],rtol=0,atol=.000006)
grid2=dense_blocks(grid,11)
np.testing.assert_allclose(grid2[:,1::2,1::2],grid)
dense=dense_blocks(grid)

for i in [10,18]:
    p=np.array(refs[i])
    im,dist,rgb=readmap(i)
    cf,res,loo=fit(gcp(),p,'UTM46S')
    mx=models(gcp())
    assert loo.max()<1.3
    assert cf[0,0]>0 and cf[1,1]<0 and abs(cf[0,1])<.01 and abs(cf[1,0])<.01, 'north-up, east-right'
    print('update',i)
    shuffled=np.array([rng.permutation(p) for _ in range(K)])
    def rms(y):
        return np.sqrt(np.sum(((np.eye(9)-mx@np.linalg.pinv(mx))@y)**2,axis=-1).mean(1))
    fake_rms=rms(shuffled)
    injected=mx@cf+rng.uniform(-.75,.75,(K,9,2))
    print('RMS < 1 px, shuffled and jittered', (fake_rms<1).sum(),(rms(injected)<1).sum(),'of',K)
    assert (fake_rms>=1).all() and (rms(injected)<1).all()
    # A transposition check cannot detect a coherent grid-label shift or a reflection.
    print('coherent east-west reversed labels RMS',round(float(rms(p.reshape(3,3,2)[:,::-1].reshape(1,9,2))[0]),3))
    # Inject the legend on pixels randomly selected in blue regions, test color crossover.
    r,g,b=im.transpose(2,0,1)
    yx=np.argwhere((b-r>75)&(r<110)&(b>145))
    yy,xx=yx[rng.integers(len(yx),size=K)].T
    noise=rng.integers(-20,21,size=(K,3))
    sampled=im[yy,xx]
    def classify(arr):return np.linalg.norm(arr-rgb,axis=-1)<45
    print('legend+noise, blue+noise, swapped red/blue+noise',*(np.count_nonzero(classify(c+noise)) for c in [rgb,sampled,rgb[::-1]]),'of',K)
    assert classify(rgb+noise).all() and not classify(sampled+noise).any()
    for title,m in [('fill45',dist<45),('fill65',dist<65),('anything with B-R<55',b-r<55),('anything dark mean<90',im.mean(-1)<90)]:
        tree=cKDTree((np.argwhere(m)[:,::-1]-cf[2])@np.linalg.inv(cf[:2]))
        dg=tree.query(gridcoords(dense))[0].reshape(2,-1)
        print(title,'center, min dense',dg[:,dg.shape[1]//2],dg.min(1))
        if title.startswith('fill'):assert (dg.min(1)>6.5).all()
    # The 5000 plausible tie perturbations are a stress test, not a probability distribution.
    pert=np.linalg.pinv(mx)@(p+rng.uniform(-1,1,(K,9,2)))
    corner=models(dense[:,::120,::120])
    shift=np.linalg.norm((corner@(pert-cf))@np.linalg.inv(cf[:2]),axis=-1)
    print('max perturbed corner displacement (km)',round(shift.max(),3))
    assert shift.max()<2
    assert not (dist[tuple(np.rint(models(grid)@cf).astype(int).T[::-1])]<65).any()
    for alt in ['quadratic','affine']:
        predicted=models(dense,alt)@fit(gcp(),p,alt)[0]
        print('alternate model',alt,'max displacement km',round(np.linalg.norm((predicted-models(dense)@cf)@np.linalg.inv(cf[:2]),axis=1).max(),3))
        assert not (dist[tuple(np.rint(predicted).astype(int).T[::-1])]<65).any()

im=np.array(Image.open('atsbf53.png'))
r,g,b=im.transpose(2,0,1)
raw=(r>200)&(g>200)&(b<90)
p=fit_atsb(grid)
assert not raw[tuple(np.rint(p[[12,37]]).astype(int).T[::-1])].any()
print('Fig53 center colors',im[tuple(np.rint(p[[12,37]]).astype(int).T[::-1])])
assert np.array_equal(raw[tuple(np.rint(p).astype(int).T[::-1])].reshape(2,-1).sum(1),[20,16])
closed=binary_closing(raw,np.ones((5,5)))
assert closed[tuple(np.rint(fit_atsb(dense)).astype(int).T[::-1])].all()
# Does the raw yellow straddle each obscured sample? Opposite pixels must both be present.
offset=np.array([z for z in product(range(-3,4),repeat=2) if np.linalg.norm(z)<=3])
xy=np.rint(p).astype(int)[:,None,:]
print('Fig53 opposite yellow pixels within 3 px',((raw[tuple((xy+offset).T[::-1])]&raw[tuple((xy-offset).T[::-1])]).any(0)).reshape(2,-1).sum(1))
# Test 5000 mock yellow patches with overlaid grid and arc strokes and wide genuine gaps.
y,x=np.mgrid[-8:9,-8:9]
theta=rng.uniform(0,np.pi,(K,1,1))
dx=x*np.cos(theta)+y*np.sin(theta)
dy=-x*np.sin(theta)+y*np.cos(theta)
def after(mask):
    return binary_closing(mask,np.ones((1,5,5)))[:,8,8].sum()
print('Mock Fig53 center recovery of 5000. 2px stroke, 2px crossing, 2px real gap, 8px real gap',after(abs(dx)>1),after((abs(dx)>1)&(abs(dy)>1)),after(abs(dx)>1),after(abs(dx)>4))
assert after(abs(dx)>1)==K and after(abs(dx)>4)==0
# Partial instrument subset. Check alternate handling of the globally invalid source.
ss=shape(json.load(open('phase2_sss_deeptow.geojson'))['features'][0]['geometry'])
print('GA invalidity',sh.is_valid_reason(ss))
for k,a in enumerate(grid):
    window=sh.box(*(a.min((0,1))-.01),*(a.max((0,1))+.01))
    clipped=sh.clip_by_rect(ss,*window.bounds)
    print('block',k,'clipped valid?',clipped.is_valid)
    for title,obj in [('as supplied',ss),('clipped repaired',sh.make_valid(clipped)),('clipped buffer0',clipped.buffer(0))]:
        hits=sh.contains_xy(obj,*a.transpose(2,0,1))
        print(title,'deep tow only at center, total',hits[2,2],hits.sum())
        assert hits.sum()==[5,0][k] and hits[2,2]==(k==0)

p=fit_atsb(grid,65)
im=np.array(Image.open('atsbf65.png')).astype(float)
px=im[tuple(np.rint(p).astype(int).T[::-1])].reshape(2,25,3)
gray=np.median(im[597:614,554:587],axis=(0,1))
print('Fig65 center, RGB and legend gray',p[[12,37]],px[:,12],gray)
print('Fig65 pixels within 30 RGB of gray', (np.linalg.norm(px-gray,axis=-1)<30).sum(1))
print('Fig65 magenta-like R-G>50 and B-G>30',((px[:,:,0]-px[:,:,1]>50)&(px[:,:,2]-px[:,:,1]>30)).sum(1))
