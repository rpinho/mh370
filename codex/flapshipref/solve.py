from inputs import *
from scipy.spatial import cKDTree
def closest(axes,grid,q):
 # Nearest shelf cell wet at both bracket depths and both UTC dates.
 eligible=np.isfinite(grid[:,1:]).all(axis=(0,1,4))
 y,x=np.where(eligible)
 a=np.c_[axes[2][y],axes[3][x]]*np.array([1.,np.cos(np.deg2rad(21))])
 j=cKDTree(a).query(q[:,2:]*[1.,np.cos(np.deg2rad(21))])[1]
 t=np.searchsorted(axes[0],q[:,0])
 wt=(q[:,0]-axes[0][t-1]);wz=(q[:,1]-axes[1][1])/(axes[1][2]-axes[1][1])
 return sum(grid[k,l,y[j],x[j]]*(z*w)[:,None]for k,w in [(t-1,1-wt),(t,wt)]for l,z in [(1,1-wz),(2,wz)])
def predict(axes,grid,q):
 fn=RegularGridInterpolator(axes,grid)
 def f(delta=0,z=None):
  v=q.copy();v[:,0]+=delta/24
  if z is not None:v[:,1]=z
  return fn(v)
 v=q.copy();v[:,0]=np.floor(v[:,0])+.5
 return {'primary':f(),'z2.5':f(z=2.5),'lower_number_depth':f(z=axes[1][1]),'higher_number_depth':f(z=axes[1][2]),'date_noon':fn(v),**{f't{x}':f(x)for x in [-24,-12,12,24]},'nearest_wet':closest(axes,grid,q)}
def mean(v):return np.mean(v,axis=0)
def norm(v):return np.linalg.norm(v,axis=-1)
def summary(o,p):
 r=o-p;sgn=mean(o*p>0);unit=norm(o)*norm(p)
 return [*mean(o),*mean(p),*mean(r),*sgn,np.mean(norm(r)),np.sqrt(np.mean(norm(r)**2)),np.mean(np.sum(o*p,axis=1)/unit),*mean(r<0)]
def block(y,h):return np.array([mean(y[h==t])for t in np.unique(h)])
def fit(res,fw,rt,speed):
 return np.array([np.sum(res*d*speed[:,None])/(speed@speed)for d in [fw,rt]])
def correct(o,fw,rt,speed,ba):
 return o-(fw*ba[0]+rt*ba[1])*speed[:,None]
def run():
 check();axes,grid=model();a,q,o,f,r,v=ship()
 p=predict(axes,grid,q);h=np.floor(24*q[:,0]).astype(int)
 l=a['local']==1;valid=np.isfinite(p['primary']).all(axis=1)
 common=np.logical_and.reduce([np.isfinite(y).all(axis=1)for y in p.values()])
 print('total/local/valid local/common local',len(o),sum(l),sum(valid&l),sum(l&common))
 assert np.all(valid==common)
 az=np.rad2deg(np.arctan2(*f.T));wt=np.ones(len(l))
 with open('paired.csv','w')as fh:
  w=csv.writer(fh,lineterminator='\n');w.writerow(['idx','UTC','local','lon','lat','course_deg','speed','obs_E','obs_N','E','N','err_E','err_N','common'])
  for i in range(len(o)):w.writerow([a['idx'][i],a['time'][i],int(l[i]),*np.round([q[i,3],q[i,2],az[i],v[i],*o[i],*p['primary'][i],*(o[i]-p['primary'][i])],7),int(common[i])])
 with open('tests.csv','w')as fh,open('bias.csv','w')as bf:
  w=csv.writer(fh,lineterminator='\n');b=csv.writer(bf,lineterminator='\n')
  names=['obs_E','obs_N','model_E','model_N','res_E','res_N','E_sign_match','N_sign_match','mean_vector_error','vector_rms','mean_cos','fraction_res_E_neg','fraction_res_N_neg']
  w.writerow(['scope','test','method','count',*names]);b.writerow(['scope','mode','N','along','right','magnitude','angle_deg','scale_percent','unit_along_E','unit_right_E','along_alone_zero_E','right_alone_zero_E'])
  for key,ix in [('local',l),('rest',~l),('NE_local',l&(az<=65)),('turn_local',l&(az>65)),('NE_rest',(~l)&(az>=45)&(az<=65))]:
   g=ix&common;u=~l&common
   if not g.any():continue
   def save(tag,obs,y,sel=g):
    for mode in ['rows','hours']:
     x,z=obs[sel],y[sel]
     if mode=='hours':x,z=block(x,h[sel]),block(z,h[sel])
     w.writerow([key,tag,mode,len(x),*np.round(summary(x,z),7)])
   for name,y in p.items():save(name,o,y)
   save('nearest_all',o,p['nearest_wet'],ix)
   res=o-p['primary']
   for kind,speed in [('fixed',wt),('proportional',v)]:
    ba=fit(res[g],f[g],r[g],speed[g])
    meanf=mean(f[g]*speed[g,None]);meanr=mean(r[g]*speed[g,None])
    deg=np.rad2deg(np.arctan2(ba[1],1+ba[0]));pct=(norm(ba+[1,0])-1)*100
    b.writerow([key,kind,g.sum(),*np.round([*ba,norm(ba),deg if kind=='proportional'else np.nan,pct if kind=='proportional'else np.nan,meanf[0],meanr[0],mean(res[g])[0]/meanf[0],mean(res[g])[0]/meanr[0]],7)])
    for tags,train in [('rest',u),('self',g),('recent6h',u&(h>=h[l].min()-6)),('restNE',u&(az>45)&(az<65))]:
     coeff=fit(res[train],f[train],r[train],speed[train]);adj=correct(o,f,r,speed,coeff)
     save(tags+'_'+kind,adj,p['primary'])
   for ang in [-3,-2,-1,1,2,3]:
    rot=np.deg2rad(ang)
    save('heading'+str(ang),correct(o,f,r,v,[np.cos(rot)-1,np.sin(rot)]),p['primary'])
   for e in [-.1,-.05,.05,.1]:
    save('fixed_along'+str(e),correct(o,f,r,wt,[e,0]),p['primary'])
    save('fixed_right'+str(e),correct(o,f,r,wt,[0,e]),p['primary'])
   print(key,g.sum(),summary(o[g],p['primary'][g]))
 with open('blocks.csv','w')as fh:
  w=csv.writer(fh,lineterminator='\n');w.writerow(['local','UTC_hour','n','course_deg','speed','obs_E','obs_N','pred_E','pred_N','err_E','err_N'])
  for group in [0,1]:
   for k in np.unique(h[l==group]):
    z=(h==k)&valid&(l==group)
    if not z.any():continue
    w.writerow([group,a['time'][z][0][:13],z.sum(),*np.round([np.rad2deg(np.arctan2(*mean(f[z]))),mean(v[z]),*mean(o[z]),*mean(p['primary'][z]),*mean(o[z]-p['primary'][z])],6)])
if __name__=='__main__':run()
