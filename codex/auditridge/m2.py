from curtin import *
def run2(v):
 k,f,h,flat=v;e=env(k);start=time.time()
 rr,z,l,b=pe.run_pe_full(e,float(f),h,flat=flat)
 # retain common-range summary, with exactly the local study M2 definition.
 arr={}
 for name in ['M1','M2']:
  for ctr,range_m in [('end',e['dist']),('legacy',5977126.595908323)]:
   arr[ctr+name]=pe.metric(rr,z,l,e['r'],b,range_m,40e3,name)
  centers=np.arange(5200,6501,20)*1000.
  arr['curve'+name]=np.array([pe.metric(rr,z,l,e['r'],b,c,40e3,name)for c in centers])
 np.savez_compressed(f'inputs/m2_{k}_{f}_{h}_{flat}.npz',**arr,km=centers/1000)
 print(v,arr['endM2'],time.time()-start,flush=True)
if __name__=='__main__':
 t=[(k,f,h,v)for f,h in [(5,1046),(15,1046),(20,1100)]for k in (('301.61','302.36')if f==20 else ('301.6','302.36'))for v in (0,1)]
 with Pool(int(os.getenv('NPROC','4'))) as p:p.map(run2,t,chunksize=1)
