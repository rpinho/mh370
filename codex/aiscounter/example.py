from method import *
from PIL import Image
u,v,m=grid()
a=np.ix_(abs(v-3500)<2200,abs(u+11500)<2400)
Image.fromarray(m[a]).save('example.png')
print('zero total',np.sum(m==0))
