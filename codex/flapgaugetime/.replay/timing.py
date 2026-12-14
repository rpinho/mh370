from trace import *
from scipy.stats import spearmanr
import csv
def tests(obs,m):
 d=m-obs[:,0]
 return dict(n=len(m),trace=np.mean(obs[:,0]),low=np.mean(obs[:,1]),high=np.mean(obs[:,2]),model=np.mean(m),bias=d.mean(),mae=np.mean(abs(d)),rms=np.mean(d*d)**.5,corr=np.corrcoef(obs[:,0],m)[0,1],rank=spearmanr(obs[:,0],m).statistic,above=np.mean(m>obs[:,2]),below=np.mean(m<obs[:,1]),outside=np.mean((m>obs[:,2])|(m<obs[:,1])),near_error=np.mean(np.maximum.reduce([np.zeros_like(m),m-obs[:,2],obs[:,1]-m])))
def save(name,rows):
 with open(name+'.csv','w')as f:
  writer=csv.DictWriter(f,rows[0].keys(),lineterminator='\n');writer.writeheader()
  for r in rows:writer.writerow({k:f'{v:.7f}'if isinstance(v,(np.floating,float))else v for k,v in r.items()})
def null(tr,m):
 tr=tr-tr.mean();m=m-m.mean()
 return np.array([(tr@np.roll(m,k))/(np.linalg.norm(tr)*np.linalg.norm(m))for k in range(len(tr))])
def run():
 t,sites=grid()
 a=image(266);audit(a)
 c=columns(a);cs=columns(a,True)
 print('axis slope/intercept',np.round(coef,6),'bridging stroke px',np.median(c[410:570,6]))
 print('calendar limits (zero-based)',[(lo,hi)for lo,hi in windows])
 assert np.isnan(cs[250,0]) and np.isfinite(c[250,0])
 controls=[];out=[];series=[]
 sitesout=[]
 for j,(lat,lon,rr,uv)in enumerate(sites[:4]):
  for z in [1,0]:
   data=uv[:,z]
   for filt in [0,1]:
    u=(np.roll(data,1,0)+data+np.roll(data,-1,0))/3 if filt else data
    for trim in ([2,3] if (j,z,filt)==(0,1,0)else [2]):
     base=(j,z,filt,trim)==(0,1,0,2)
     wid=np.zeros(len(t),int)
     for ii,(lo,hi)in enumerate(windows):wid[(t>=lo+trim)&(t<hi+1-trim)]=ii+1
     tm=t[wid>0];w=wid[wid>0]
     vv=u[wid>0];model=np.linalg.norm(vv,axis=1)
     assert np.isfinite(model).all()
     if base:
      oro=rose(image(268))
      hist=np.bincount((np.floor(np.degrees(np.arctan2(vv[:,0],vv[:,1]))/22.5+.5).astype(int)%16),minlength=16)/len(vv)
      print('direction obs,sum/model',np.round(oro,3),round(oro.sum(),3),np.round(hist,3))
      print('model mean east,north',np.round(vv.mean(0),5),'negative-u fraction',round(np.mean(vv[:,0]<0),4))
      print('west sector obs/model',round(oro[12],3),round(hist[12],3),'east',round(oro[4],3),round(hist[4],3))
      print('both W+E ±33.75 deg',round(oro[[3,4,5,11,12,13]].sum(),3),round(hist[[3,4,5,11,12,13]].sum(),3))
     for label,cal,lag,col,avg in [('primary','fit',0,0,False)]+([('piece','piece',0,0,False),('ends','ends',0,0,False),('daily','fit',0,0,True),('center','fit',0,4,False),('weighted','fit',0,3,False),('pure','fit',0,0,False),('local','fit',1/6,0,False)]if base else [])+([(f'lag{h}','fit',h/24,0,False)for h in [-24,-12,-4,0,4,12,24]] if trim==3 else []):
      obs=sample(cs if label=='pure' else c,tm+lag,cal,avg,allow_missing=(label=='pure'))
      obs[:,0]=obs[:,col]
      ok=np.isfinite(obs).all(axis=1)
      if label!='pure':assert ok.all()
      for i in [1,2,0]:
       wh=(w==i if i else np.ones(len(w),bool))&ok
       r=tests(obs[wh],model[wh])
       out.append(dict(site=j,lat=lat,lon=lon,km=rr,depth=[2.5,7.5][z],mean3=filt,trim=trim,variant=label,window=i,**r))
       if base and label=='primary':
        print('primary',i,' '.join(f'{k} {v:.5f}'for k,v in r.items()))
        if i:
         q=null(obs[wh,0],model[wh]);controls.append(q)
         print('rotation counts >= observed',np.sum(q>=q[0]-1e-10),'of',len(q))
      if base and label=='primary':
       print('thickness px, speed span',np.round(np.percentile(obs[:,6],[5,50,95]),4),np.round(np.percentile(obs[:,2]-obs[:,1],[5,50,95]),4))
       for i,v in enumerate(tm):series.append(dict(date=(jan+timedelta(days=v)).date().isoformat(),pixel=where(v),window=w[i],speed_center=obs[i,0],ink_lo=obs[i,1],ink_hi=obs[i,2],east=vv[i,0],north=vv[i,1],model=model[i]))
 q=(controls[0][:,None]+controls[1][None,:])/2
 print('pair of rotations, mean r',round(q[0,0],5),np.sum(q>=q[0,0]-1e-10),'of',q.size,'95%',round(np.quantile(q,.95),5))
 save('runs',out);save('series',series)
if __name__=='__main__':run()
