import numpy as np
def gain(z):
 # SNPP DNB 15-bit XDR table 4.1.2-2. Return one-hot stage from packed word, zero for fill.
 return np.select([z<0,z<16384,z<24576,z<32768],[0,1,2,4],default=0).astype('u1')
def check():
 w=np.arange(-999,32769,dtype='i4')
 bits=[(1,1,2,4)[n>>13] if 0<=n<=32767 else 0 for n in w]
 assert np.array_equal(bits,gain(w))
if __name__=='__main__':check()
