from explore import *
H=np.load('T19.npz')['z']
V=np.load('G25.npz')['z']
if __name__=='__main__':
 for c in [T==11,add,oi,unexplained,unexplained&(base>1)]: print('hist',np.unique(H[c],return_counts=True))
 for k in loc:print(k,np.unique(H[dist(k)<3],return_counts=True))
