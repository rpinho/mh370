from estimates import *
import pymupdf as fitz
# Fixed illustrative mechanisms near the published 10/20 degree choices.
# This deployment informed those choices, so this is a benchmark, not validation.
def rotate(v,deg):
 a=np.radians(deg)
 return np.array([np.cos(a)*v[0]-np.sin(a)*v[1],np.sin(a)*v[0]+np.cos(a)*v[1]])
def compare():
 a=movie();p=extract(a);t=np.arange(16)*150.;metres=scale(a[0])[2]
 out=[]
 for label,idx in [('full',slice(None)),('first',slice(0,8)),('second',slice(8,16))]:
  v=slope(p[idx],t[idx])*metres
  v-=v[1].copy()
  f,u=v[0],v[2]
  delta=f-u
  w=(p[idx,-1]-[228,210]).mean(axis=0)*[1.,-1.]
  unit=w/np.linalg.norm(w)
  print(label,'Δvector norm, angle vs wind and undrogued',np.linalg.norm(delta),offset(unit,delta),offset(u,delta))
  for deg in [0,10,16,20]:
   for method,pred in [('rotate_total_from_undrogued',rotate(u+u*.10/np.linalg.norm(u),deg)),('add_wind_rotated_increment',u+rotate(.10*unit,deg)),('rotate_total_from_wind',rotate(unit*(.10+np.linalg.norm(u)),deg))]:
    out.append([label,method,deg,*np.round(np.r_[f,u,unit,delta,np.linalg.norm(delta),offset(unit,delta),pred,np.linalg.norm(f-pred)],6)])
 with open('contrast.csv','w')as h:
  writer=csv.writer(h,lineterminator='\n')
  writer.writerow(['window','method','degrees_left','genuine_E','genuine_N','undrogued_E','undrogued_N','wind_unit_E','wind_unit_N','delta_E','delta_N','delta_norm','delta_left_of_wind_deg','prediction_E','prediction_N','vector_error_m_s'])
  writer.writerows(out)
if __name__=='__main__':compare()
