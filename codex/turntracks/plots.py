import numpy as np,csv
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates,binary_erosion,binary_dilation
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
h=np.load('field.npz');L,T=h['origin'];depth=np.unpackbits(h['mask'],axis=1)
def reference(xy,epsg=32745):
 x,y=np.asarray(xy).T
 return np.array(Transformer.from_crs(3857,epsg,always_xy=True).transform(L+1050*x,T-1050*y)).T*[1,-1]*.001
points=np.array([[452,292],[573,174],[765,117],[626,156],[269,487],[50,650],[115,885],[627,600],[344,487],[360,455]])
truth={801:[[292,121],[375,70],[481,66],[403,73],[179,192],[59,258],[68,371],[349,296],[212,202],[221,192]],804:[[234,156],[297,118],[386,114],[320,127],[134,210],[34,277],[36,376],[281,301],[161,224],[171,214]]}
def model(pt,kind):
 x,y=np.asarray(pt).T
 if kind=='similar':
  return np.stack([np.column_stack([x,-y,np.ones(len(x)),np.zeros(len(x))]),np.column_stack([y,x,np.zeros(len(x)),np.ones(len(x))])],axis=1)
 if kind=='affine':
  a=np.column_stack([x,y,np.ones(len(x))]);return np.stack([np.column_stack([a,a*0]),np.column_stack([a*0,a])],axis=1)
def fit(a,b):return np.linalg.lstsq(a.reshape(-1,a.shape[-1]),np.asarray(b).ravel(),rcond=None)[0]
def evaluate(k,epsg,kind):
 A=model(reference(points,epsg),kind)
 b=fit(A[:8],truth[k][:8])
 return (A@b)
if __name__=='__main__':
 for j in [801,804]:
  print('truth',truth[j])
  for e in [32745,32746,3857]:
   for k in ['similar','affine']:print(e,k,evaluate(j,e,k).round(1).tolist())
