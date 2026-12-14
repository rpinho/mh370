import survey
from survey import arc,g,np,csv
from scipy.ndimage import label
def edges():
 scan=survey.load()
 rows=[q for q in csv.DictReader(open('centres.csv'))if q['window']=='core']
 x,y=np.asarray([(float(r['lon']),float(r['lat']))for r in rows]).T
 a=np.load('display.npz')
 lx,ty,sx,sy,nx,ny=a['ref1']
 x0=int((x.min()-lx-.50)/sx);x1=int((x.max()-lx+.50)/sx)
 y0=int((ty-y.max()-.40)/sy);y1=int((ty-y.min()+.40)/sy)
 dt=np.unpackbits(a['mask1'][y0:y1],axis=-1)[:,x0:x1].astype(bool)
 blank,nn=label(~dt,np.ones((3,3)))
 i,j=np.where(blank>0)
 lon=lx+(x0+j+.5)*sx;lat=ty-(y0+i+.5)*sy
 from survey import sample
 seen={k:sample(a['mask'+str(u)],a['ref'+str(u)],lon,lat)for u,k in enumerate(['auv','dt','dhj','ph'])}
 seen['display']=np.logical_or.reduce(list(seen.values()))
 print('rough bounds',len(i),nn,int(seen['display'].sum()),flush=True)
 # Azimuthal equidistant approximation for filtering, exact geodesic for final evaluation.
 approx=np.min([np.hypot((lon-u)*88.,(lat-v)*111.)for u,v in zip(x,y)],axis=0)
 keep=approx<31
 D=np.asarray([g.inv(np.full(keep.sum(),u),np.full(keep.sum(),v),lon[keep],lat[keep])[2]for u,v in zip(x,y)])
 d=D.min(axis=0)/1000
 hits=np.flatnonzero(keep);ids=blank[i[keep],j[keep]]
 res=[]
 for idx in np.unique(ids[d<=30]):
  z=np.flatnonzero((ids==idx)&(d<=30));w=hits[z]
  near=z[d[z].argmin()];k=hits[near]
  res.append(dict(group=idx,empty_DT=len(w),empty_union=int((~seen['display'][w]).sum()),auv=int(seen['auv'][w].sum()),dt_wfs=int(scan(lon[w],lat[w])['dt_vector'].sum()),lon=lon[k],lat=lat[k],d_km=d[near],from_lat=y[D[:,near].argmin()]))
 if len(res):arc.out('edges',res)
 print('groups, dt blank, union blank, min distance',len(res),sum(z['empty_DT']for z in res),sum(z['empty_union']for z in res),min(z['d_km']for z in res))
if __name__=='__main__':edges()
