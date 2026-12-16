import pe,numpy as np,json,time,os,sys
from multiprocessing import Pool
def env(k):
 with np.load('inputs/'+k+'.npz')as d:return {i:d[i] if d[i].ndim else float(d[i]) for i in d}
def tl(z,l,depth):
 return np.array([np.interp(depth,z,line)for line in l.T])
def run(t):
 k,h,f,n=t;start=time.time();e=env(k);lam=1500/f
 assert e['zb'][0]>h
 r,z,l=pe.run_pe(e,f,h,dz=.025*lam/n,dr=2*lam/n)
 i=np.where((z>=10-1e-6)&(z<=50+1.e-6))[0]
 p=tl(z,l,30.)
 avg=-10*np.log10(np.mean(10**(-l[i]/10),axis=0))
 np.savez_compressed(f'inputs/result_{k}_{h}_{f}_{n}.npz',r=r,point=p,surface=avg)
 print(k,h,f,n,round(time.time()-start,2),z[np.argmin(abs(z-30))],flush=True)
if __name__=='__main__':
 tasks=[(k,1100,20,1) for k in ('301.61','302.36','301.6')]+[('legacy'+k,1046,f,1)for f in (15,5) for k in ('301.6','302.36')]
 if len(sys.argv)>1:tasks=json.load(open(sys.argv[1]))
 with Pool(int(os.getenv('NPROC','5')))as p:p.map(run,tasks,chunksize=1)
