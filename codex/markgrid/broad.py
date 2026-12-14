from rank import *
def run():
 masks=[]
 rows=[]
 for j in range(5):
  a=[np.load(f'seeds/s{j}_{i}.npz')for i in range(2)]
  lat,lon,chi=[np.concatenate([t[k]for t in a]) for k in ('end_lat','end_lon','chi2_red')]
  ids=cKDTree(xyz(lo,la)).query(xyz(lon,lat))[1]
  px=dist[ids];py=np.sign(sat(lon,lat)-sat(lo[ids],la[ids]))*geo.inv(lon,lat,lo[ids],la[ids])[2]/1852
  weight=normal(np.exp(np.clip(-6*(chi-chi.min()),-30,0)))
  fine=(np.diff(ndtr((s[:,None]-px)/3),axis=0)*weight)@np.diff(ndtr((d[:,None]-py)/3),axis=0).T
  masks.append(score(A,fine)[1])
 # Evaluate geodesic circles at all aligned centers. Train on one run, score against all other runs.
 g=np.array(masks)
 for radius in [10,25,50,100]:
  from scipy.sparse import csr_matrix
  t=cKDTree(xyz(x.ravel(),y.ravel()));cx=x[2::5,2::5].ravel();cy=y[2::5,2::5].ravel()
  nb=t.query_ball_point(xyz(cx,cy),2*np.sin(radius*1.01/(2*6371.0088)))
  i=np.repeat(np.arange(len(cx)),list(map(len,nb)));k=np.concatenate(nb)
  dist_m=wgs.inv(cx[i],cy[i],x.ravel()[k],y.ravel()[k])[2]
  q=dist_m<=radius*1000
  F=csr_matrix((np.ones(q.sum()),(i[q],k[q])),shape=(len(cx),x.size))
  mass=F@g.reshape(5,-1).T
  orig=ri*22+rj
  for label,m in [('original',orig),('minimum',np.argmax(mass.min(1))),('average',np.argmax(mass.mean(1)))]+[(f'exclude{j}',np.argmax(np.delete(mass,j,axis=1).mean(1)))for j in range(5)]:
   chk=wgs.inv(x.ravel(),y.ravel(),np.full(x.size,cx[m]),np.full(x.size,cy[m]))[2].reshape(x.shape)<=radius*1000
   assert np.max(abs(g[:,chk].sum(1)-mass[m]))<1e-10
   rows.append([radius,label,cy[m],cx[m],*mass[m],np.min(mass[m]),np.mean(mass[m]),mass[m,int(label[-1])] if label.startswith('exclude') else ''])
 save('broad','radius_km fit lat lon original r1 r2 r3 r4 min mean held_out',rows)
if __name__=='__main__':run()
