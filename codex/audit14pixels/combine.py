import numpy as np
from pathlib import Path
from collections import defaultdict
def accumulate(k,output):
 with np.load('grid%d.npz'%k)as f:
  ix,area,t,a,v,o,l,e,keep,slope=[f[z] for z in 'ix area tow auv v o alpha extent keep slope'.split()]
 h,w=keep.shape
 if k>=32:
  with np.load('sample%d.npz'%k)as d:
   flags=d['flags'].reshape(h,7,w,7).transpose(0,2,1,3)[keep].reshape(-1,49)
  center=(flags[:,24]>0)
  n=(flags>0).mean(1)
  sub1=(flags[:,::2]>0).mean(1)
  sub2=(flags[:,1::2]>0).mean(1)
  for i,name in enumerate(['gp','dhj','auv','dt']):
   val=((flags&(1<<i))>0).mean(1)
   output['layer_'+name]+=np.bincount(ix,area*val,minlength=960)
   output['unique_'+name]+=np.bincount(ix,area*(flags==(1<<i)).mean(1),minlength=960)
 else:
  center=sub1=sub2=n=np.zeros(len(ix))
 m=l|v
 def add(name,values):
  output[name]+=np.bincount(ix,area*values,minlength=960)
 def case(name,f):
  add('atsb_'+name,f);add('union_'+name,np.where(o,1.,f))
  add('pod_'+name,a*o+(1-a*o)*t*f)
  add('dep_'+name,a*o+np.where(o,np.maximum(t-a,0.),t)*f)
 add('area',1);add('slope',slope);add('oi',o);add('extent',e)
 for name,b in [('source',m),('vector',v),('alpha',l),('native',n),('center',center),('even',sub1),('odd',sub2),('add',np.where(m,1,n)),('remove',m*n),('inside',np.where(e,n,m)),('outside',np.where(e,m,n))]:case(name,b)
 for tag,mask in [('miss_in',e&~m),('miss_out',~e&~m),('excess_alpha',l&~v),('excess_vector',v&~l),('excess_both',v&l)]:
  z=mask*(n if tag.startswith('miss') else 1-n)
  add(tag,z);add(tag+'_beyond_oi',z*~o);add(tag+'_detect',z*t*(1-a*o))
 print(k,len(ix),round(np.dot(area,m),1),round(np.dot(area,n),1))
def main():
 out=defaultdict(lambda:np.zeros(960))
 for k in range(25,40):accumulate(k,out)
 z={name:(x/out['area'] if name!='area' else x).reshape(60,16) for name,x in out.items()}
 with np.load('grid_2d_coverage_pod.npz') as d:
  for x,y in [('area','area_km2'),('pod_source','pod_eff'),('atsb_source','atsb_frac'),('union_source','any_sonar_frac'),('oi','oi_frac'),('slope','mean_slope_deg')]:
   print(x,abs(z[x]-d[y]).max());np.testing.assert_allclose(z[x],d[y],atol=1e-9,rtol=1e-11)
 np.savez_compressed('results.npz',**z)
if __name__=='__main__':main()
