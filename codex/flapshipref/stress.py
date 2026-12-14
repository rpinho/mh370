from solve import *
def right(x):return np.c_[x[:,1],-x[:,0]]
def coeff(X,y):
 return np.array([np.sum(X*y),np.sum(right(X)*y)])/np.sum(X**2)
def transfer(X,b):return b[0]*X+b[1]*right(X)
def rms(x):return np.sqrt(np.mean(np.sum(x*x,axis=1)))
def run():
 a,q,o,f,r,v=ship();axes,g=model();p=predict(axes,g,q)['primary']
 l=a['local']==1;ok=np.isfinite(p).all(axis=1);u=~l&ok;z=l&ok;hours=np.floor(24*q[:,0]).astype(int)
 e=o-p;shipv=v[:,None]*f;ang=np.rad2deg(np.arctan2(*f.T));turn=ang>65
 recent=hours>=hours[l].min()-6
 d=np.floor(q[:,0])-day('2014-12-01T00:00Z')+1
 with open('segments.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n')
  w.writerow(['train','velocity_basis','N','along','right','angle_err_deg','scale_pct','mean_local_E','mean_local_N','local_rms','NE_E','NE_N','turn_E','turn_N'])
  for key,reg in [('nonlocal',u),('Dec1',u&(d==1)),('Dec2',u&(d==2)),('Dec3',u&(d==3)),('recent',u&recent),('local',z),('NE',z&~turn),('turn',z&turn)]:
   for mode,X in [('ground',shipv),('relative',shipv-p),('obsref',shipv-o)]:
    ba=coeff(X[reg],e[reg])
    correction=transfer(X,ba)
    # obs=ship+K(true-ship), so for X=ship-p, K=I-B
    # use X=ship-obs to obtain empirical predictive correction without knowing true p
    if mode=='relative':
     kval=complex(1-ba[0],-ba[1]);c=1/kval-1
     correction=transfer(shipv-o,[c.real,c.imag])
    elif mode=='obsref':kval=1/complex(1+ba[0],ba[1])
    else:kval=complex(1-ba[0],-ba[1])
    err=e-correction
    w.writerow([key,mode,sum(reg),*np.round([*ba,np.degrees(np.angle(kval)),100*(abs(kval)-1),*mean(err[z]),rms(err[z]),*mean(err[z&~turn]),*mean(err[z&turn])],6)])
 # Compare nearby pre- and post-turn residual fields and forecast transferred turns, avoiding course change itself
 with open('turn.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n')
  w.writerow(['window_min','start','end','pre_n','post_n','pre_course','post_course','measured_jump_E','measured_jump_N','model_jump_E','model_jump_N','residual_jump_E','residual_jump_N','fit_ground_jump_E','fit_ground_jump_N','fit_relative_jump_E','fit_relative_jump_N','along_if_uniform','right_if_uniform'])
  for window in [10,15,20,25,30]:
   tt=q[:,0]*1440
   left=day('2014-12-03T09:30:00Z')*1440;post=day('2014-12-03T09:42:00Z')*1440
   pre=z&(tt<left)&(tt>=left-window);after=z&(tt>=post)&(tt<post+window)
   assert pre.sum()>2 and after.sum()>2
   def jump(v):return mean(v[after])-mean(v[pre])
   dv=jump(shipv);err=jump(e)
   pred=transfer(dv[None],coeff(shipv[u],e[u]))[0]
   x=shipv-p;rel=transfer(jump(x)[None],coeff(x[u],e[u]))[0]
   w.writerow([window,'09:30','09:42',pre.sum(),after.sum(),*np.round([ang[pre].mean(),ang[after].mean(),*jump(o),*jump(p),*err,*pred,*rel,*coeff(dv[None],err[None])],6)])
 with open('blocksensitivity.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['trial','train_n','local_E','local_N','rms'])
  for hh in np.unique(hours[u])[:-5]:
   mask=u&(hours>=hh)&(hours<hh+6)
   ba=coeff(shipv[mask],e[mask])
   delta=e[z]-transfer(shipv[z],ba)
   w.writerow([hh,mask.sum(),*np.round([*mean(delta),rms(delta)],7)])
 # vector cross-validation by leaving out one full local hour
 for y in [e[z],e[z]-transfer(shipv[z],coeff(shipv[u],e[u]))]:
  h=hours[z];s=np.array([mean(y[h!=hh])for hh in np.unique(h)])
  print('leave-hour-out E and N range',s.min(axis=0),s.max(axis=0))
 # Remove adjacent exact velocity duplicates, assess robust relative heading and disagreement
 distinct=np.r_[True,(np.diff(o,axis=0)!=0).any(axis=1)]
 print('distinct',sum(z&distinct),sum(u&distinct),mean(e[z&distinct]))
 for sel in [z,u]:
  sign=np.sign(o[sel])==np.sign(p[sel])
  print('sign matches',sign.sum(axis=0),'n',sel.sum(),'west obs/model',np.sum(o[sel,0]<0),np.sum(p[sel,0]<0))
  for threshold in [.02,.05,.1]:
   good=(np.abs(o[sel])>threshold)&(np.abs(p[sel])>threshold)
   print('threshold',threshold,'match',np.sum(sign&good,axis=0),'n',np.sum(good,axis=0))
if __name__=='__main__':run()
