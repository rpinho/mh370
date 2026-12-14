from movie import *
import math,csv
def scale(frame):
 xt=np.where(frame[571,:,0]<40)[0][-10:]
 yt=np.where(frame[:,74,0]<40)[0][:10]
 assert list(xt)==[137,217,297,376,456,536,616,696,776,856]
 assert list(yt)==[77,132,187,241,296,351,405,460,515,569]
 dx,x0=np.polyfit(xt,147.278+.002*np.arange(10),1)
 dy,y0=np.polyfit(yt,-43.060-.001*np.arange(10),1)
 assert max(abs((xt*dx+x0-147.278-.002*np.arange(10))/dx))<.75
 assert max(abs((yt*dy+y0+43.060+.001*np.arange(10))/dy))<.75
 phi=np.deg2rad(-43.064)
 e2=.006694379990141317;v=1-e2*np.sin(phi)**2
 M=6378137*(1-e2)/v**1.5;N=6378137*np.cos(phi)/np.sqrt(v)
 return np.array([dx,dy]),np.array([x0,y0]),np.deg2rad([dx,dy])*[N,M]
def extract(mov,th=55):
 series=[]
 for i in range(2,18):
  a=locate(mov[i],th)
  q={k:np.array([z[:2]for z in a[k]])for k in a}
  assert len(q['mag'])==1 and len(q['blue'])==3 and len(q['red'])==(3 if i<=12 else 2),(i,th,q)
  # sort drifters from west to east, restore multiplicity of western merged red pair
  blue=q['blue'][np.argsort(q['blue'][:,0])]
  red=q['red'][np.argsort(q['red'][:,0])]
  assert np.min(np.diff(blue[:,0]))>20
  if len(red)==2:red=np.vstack((red[0],red))
  wind=mov[i,195:285,160:232].astype(int)
  yy,xx=np.where((np.minimum(wind[:,:,1],wind[:,:,2])-wind[:,:,0])>50)
  x,y=np.array([xx+160,yy+195])
  j=np.argmax((x-228)**2+(y-210)**2)
  tip=np.array([x[j],y[j]])
  series.append(np.vstack([q['mag'][0],blue.mean(axis=0),red.mean(axis=0),blue,tip]))
 return np.array(series)
def slope(a,sec):
 z=sec-sec.mean()
 return (a*z[:,None,None]).sum(axis=0)/(z@z)
def offset(x,y):
 return np.degrees(np.arctan2(x[...,0]*y[...,1]-x[...,1]*y[...,0],(x*y).sum(axis=-1)))
def diagnostics(p,dt,scale,baseline=1,method='ols'):
 velocity=slope(p,dt)*scale if method=='ols' else (p[-1]-p[0])*scale/(dt[-1]-dt[0])
 v=velocity-velocity[baseline]
 f,b=v[0],v[2]
 wind=(p[:,-1]-[228,210]).mean(axis=0)*[1.,-1.]
 return np.array([np.linalg.norm(f),np.linalg.norm(b),np.linalg.norm(f)-np.linalg.norm(b),offset(b,f),offset(wind,f),offset(wind,b)])
def output():
 mov=movie();d,zero,metres=scale(mov[0]);p=extract(mov)
 t=np.arange(2,18)*150.
 print('metres per pixel',metres)
 names=['genuine_rel_drogued_m_s','undrogued_rel_drogued_m_s','speed_increment_m_s','left_relative_undrogued_deg','left_relative_wind_arrow_deg','undrogued_left_relative_wind_arrow_deg']
 with open('digitized.csv','w')as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['frame','s_after_1210_UTCplus10']+[k+'_'+z for k in ['genuine','drogued_mean','undrogued_mean','drogued_w','drogued_middle','drogued_e']for z in ['lon','lat']]+['undrogued_west_pair_merged','wind_tip_x','wind_tip_y'])
  for j,z in enumerate(p):w.writerow([j+2,int(t[j]),*np.round(z[:-1]*d+zero,7).ravel(),int(j+2>=13),*z[-1]])
 with open('metrics.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['frames','baseline','fit',*names])
  for label,idx in [('2-17',slice(0,16)),('2-9',slice(0,8)),('10-17',slice(8,16)),('2-12',slice(0,11)),('3-16',slice(1,15))]:
   for ref in [1,3,4,5]:
    for method in ['ols','endpoint']:
     out=diagnostics(p[idx],t[idx],metres,ref,method)
     if ref==1 and method=='ols':print(label,np.round(out,4))
     w.writerow([label,{1:'mean',3:'west',4:'middle',5:'east'}[ref],method,*np.round(out,6)])
 return mov,p,t,metres
if __name__=='__main__':output()
