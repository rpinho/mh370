from compare import *
def run_buoys():
 rows=[]
 for row in csv.DictReader(open('buoys.csv')):
  if row['layer']!='surface':continue
  assert row['start']=='2014-03-08T00:00:00Z' and row['obs_status']=='exact'
  time=int(row['days'])*24
  pos=np.array([[float(row['start_lon']),float(row['start_lat'])]])
  target=np.array([[float(row['obs_lon']),float(row['obs_lat'])]])
  for name,cur in model.items():
   m.c=cur;m.w=winds['R1']
   try:
    q=m.run(pos,np.zeros(1),t0=0.,t1=time,dt=.5)[0]
    b=m.run(pos,np.zeros(1),t0=0.,t1=time,dt=.25)[0]
    err=float(m.dist(q,target)[0])
    step=float(m.dist(q,b))
    assert np.isfinite(err)
   except ValueError:
    err=step=np.nan;q=[np.nan,np.nan]
   rows.append(dict(ID=row['ID'],model=name,days=row['days'],lon_start=pos[0,0],lat_start=pos[0,1],lon_obs=target[0,0],lat_obs=target[0,1],lon_pred=round(q[0],6),lat_pred=round(q[1],6),error_km=round(err,3),stationary_km=round(float(m.dist(pos,target)[0]),3),step_km=round(step,5),hycom_independent_km=row['error_km']))
 with open('drifter.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':run_buoys()
