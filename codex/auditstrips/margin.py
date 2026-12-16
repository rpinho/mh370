from strip import *
for k in [34,36,38,41,44]:
 a=read(k)
 for l,h in [(80,300),(380,565)]:
  outside=np.where(np.any(a[:,l:h]>220,axis=1))[0]
  print(k,l,np.sum(a[32:250,l:h]>220),outside[outside<144].max(initial=-1),outside[outside>=144].min(initial=288))
