from curtin import *
import csv
saved=json.load(open('c5_result.json'))
def level(x):return -10*np.log10(np.mean(10**(-x/10)))
def run(t):
 name,h,f,n,flat=t
 e=env(name);start=time.time();lam=1500/f
 rr,z,l,b=pe.run_pe_full(e,float(f),h,flat=flat,dz=.025*lam/n,dr=2*lam/n)
 # Use nearest depth node for the plotted slice. Also average intensity over a narrow band.
 du=800 if name=='fwd' else (500 if h==800 else 500)
 idx=np.argmin(abs(z-du));p=l[idx]
 band=-10*np.log10(np.mean(10**(-l[abs(z-du)<=50]/10),axis=0))
 r=e['r'];km=rr/1000
 mask=(r>1500e3)&(r<4500e3);crest=r[np.argmin(np.where(mask,e['zb'],np.inf))]
 center=np.arange(crest-400e3,crest+400e3+1,20e3)
 m=np.array([pe.metric(rr,z,l,r,b,c,40e3,'M2')for c in center])
 mm=pe.all_metrics(rr,z,l,r,b,e['dist'])
 # No flat-bottom correction applied to the paper-style slice.
 record=dict(name=name,h=h,f=f,n=n,flat=flat,crest=crest,depth=e['zb'][np.argmin(abs(r-crest))],z=z[idx],nearend=p[np.argmin(abs(km-e['dist']/1e3))],endpoint_km=km[np.argmin(abs(km-e['dist']/1e3))],dist=e['dist'],**mm)
 label=f'{name}_{h}_{f}_{n}_{flat}'
 np.savez_compressed('inputs/profile_'+label+'.npz',x=rr-crest,p=p,band=band,center=center-crest,m=m,**record)
 print(label,round(time.time()-start,2),round(crest/1000,2),record['depth'],round(record['nearend'],2),flush=True)
if __name__=='__main__':
 tasks=[(a,b,c,d,flat)for a,b,c,d in [('rev',845,5,1),('rev',845,15,1),('rev',845,7,1),('fwd',500,7,1),('rev',800,7,1),('fwd',500,7,2)]for flat in (0,1)]
 with Pool(int(os.getenv('NPROC','5')))as p:p.map(run,tasks,chunksize=1)
