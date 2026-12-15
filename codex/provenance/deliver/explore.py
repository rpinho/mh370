from inspect_cells import *
ref=np.load('phase1.npz')
mask=ref['mask']; oi=ref['oi']; ga=ref['near']; interp=ref['interp']; mean=ref['mean']; ok=ref['count']>0; anydata=ok|mask
add=(T==11)&(S==0)
unexplained=(T==11)&~anydata
base=nd.distance_transform_edt(~anydata,sampling=(.462,.378))
gap=nd.distance_transform_edt(~ok,sampling=(.462,.378))
def p(m):return np.nanround(m,2) if False else np.nanpercentile(m,[0,25,50,75,95,100])
if __name__=='__main__':
 for name,m in [('all',np.ones_like(add)),('AGSO',(S==10118)|(S==10125)),('zero',S==0),('add',add),('multibeam',T==11),('newinside',add&oi),('newoutside',add&~oi),('unexplained',unexplained),('unexplainedInside',unexplained&oi)]:
  print(name,m.sum(),(m&ok).sum(),(m&mask).sum(),(m&anydata).sum(),(m&oi).sum(),p(base[m]),p(gap[m]))
  print('mae G vs ga',np.round(p(abs(G[m]-mean[m])),1),' G vs B',np.round(p(abs(G[m]-B[m])),1))
 for k in loc:
  r=dist(k);q=np.unravel_index(r.argmin(),r.shape)
  print(k,round(ga[q],1),round(mean[q],1),int(G[q]),int(B[q]),mask[q],np.unique(S[r<3],return_counts=True),r[unexplained].min())
