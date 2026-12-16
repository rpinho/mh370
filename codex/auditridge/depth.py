from curtin import *
def depth(n):
 e=env('fwd');rr,z,l,b=pe.run_pe_full(e,7.,500.,dr=2*(1500/7)/n,dz=.025*(1500/7)/n)
 with np.load(f'inputs/profile_fwd_500_7_{n}_0.npz') as old:
  crest=old['crest'];floor=np.interp(rr,e['r'],b)
  i,j=[np.argmin(abs(z-v))for v in [800,1500]]
  np.testing.assert_allclose(l[i],old['p'],rtol=0,atol=1e-7)
  np.savez_compressed(f'inputs/slice_{n}.npz',x=rr-crest,bottom=floor,p800=l[i],p1500=l[j],z800=z[i],z1500=z[j])
  print(n,z[i],z[j],flush=True)
if __name__=='__main__':
 for n in [1,2]:depth(n)
