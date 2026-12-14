from loc import *
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt
from scipy.ndimage import label as lab
def controls():
 rng=np.random.default_rng(181814)
 mask=np.zeros((1024,1024),bool)
 for y in range(16,1024,32):
    for x in range(16,1024,32):mask[y-5:y+6,x-5:x+6]=True
 iy,ix=np.indices(mask.shape)
 nearest=cKDTree(np.argwhere(mask))
 ed=edt(~mask)
 points=np.argwhere(mask)
 selected=points[rng.integers(len(points),size=4096)]
 displaced=(selected+np.array([12,0]))%1024
 assert np.all(ed[tuple(selected.T)]==0) and np.all(ed[tuple(displaced.T)]>=2)
 for pts in [selected,displaced]:
    assert np.allclose(nearest.query(pts)[0],ed[tuple(pts.T)])
 assert lab(mask)[1]==lab(mask,np.ones((3,3)))[1]==1024
 assert not mask[0,0] and np.count_nonzero(mask)==1024*121
 print('4096 injected ok, 4096 scrambled ok, 1024 masks agree and are bounded')
if __name__=='__main__':controls()
