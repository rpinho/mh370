import os,sys,csv
from pathlib import Path
out=Path.cwd();os.chdir('../../flapgauge/src');sys.path[:0]=['.','../h5']
from fncm import Range,h5py,np
r=list(csv.DictReader(open('fncm_firstbin.csv')))
with h5py.File(Range('new_GL_PR_AD_FNCM.nc',False),'r')as f:
 ii=slice(1731468,1732886)
 assert [int(v['idx'])for v in r]==list(range(ii.start,ii.stop))
 assert np.all(f['TIME_QC'][ii]==1) and np.all(f['POSITION_QC'][ii]==1)
 z,u,v,dq,uq,vq=[f[n][ii,:]for n in ['DEPH','EWCT','NSCT','DEPH_QC','EWCT_QC','NSCT_QC']]
 valid=(dq==1)&(uq==1)&(vq==1)&(np.abs(u)<5)&(np.abs(v)<5)
 output=[]
 for j,row in enumerate(r):
  if row['good']!='1'or abs(float(row['depth_m'])-52.34)>.01:continue
  assert valid[j,0]and abs(float(row['ew_ms'])-u[j,0])<1e-6
  for target in [244.34,484.34,1012.34]:
   cand=np.flatnonzero(valid[j]& (np.abs(z[j]-target)<.01))
   if len(cand)==0:continue
   k,=cand;output.append([row['idx'],target,k,u[j,k],v[j,k]])
with (out/'bins.csv').open('w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('idx z bin east north'.split());w.writerows(output)
print('paired bins',len(output))
