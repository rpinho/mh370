from setupgrid import *
def stats(p):
 ip,jp=np.rint(p).astype(int)
 s=np.arange(-10,11)
 i,j=np.meshgrid(ip+s,jp+s,indexing='ij')
 lo,la=ll(*p)
 geod=pyproj.Geod(ellps='WGS84');X,Y=ll(i,j)
 az,b,d=geod.inv(np.full(X.shape,lo),np.full(X.shape,la),X,Y)
 sel=d<=1000
 val=Z[i[sel],j[sel]]
 if not np.isfinite(val).all():return None
 out=dict(depth=-sample(p),nearest=-Z[ip,jp],cells=len(val),relief=np.ptp(val),p90p10=np.quantile(val,.9)-np.quantile(val,.1))
 for m in [1,2,4]:
  slopes=[];spacings=[]
  for di,dj in [(m,0),(0,m)]:
   k=(slice(di,None),slice(dj,None));q=(slice(None,-di or None),slice(None,-dj or None))
   z=sel[k]&sel[q]
   dist=geod.inv(X[k][z],Y[k][z],X[q][z],Y[q][z])[2]
   dz=abs(Z[i[k][z],j[k][z]]-Z[i[q][z],j[q][z]])
   slopes.extend(np.degrees(np.arctan(dz/dist)));spacings.extend(dist)
  out.update({f'm{slope}_{m}':v for slope,v in [('in_pitch',np.min(spacings)),('ax_pitch',np.max(spacings)),('ax_deg',max(slopes)),('edian_deg',np.median(slopes)),('ean_deg',np.mean(slopes))]})
 return out
def main():
 rng=np.random.default_rng(19);rows=[]
 for s,pt in enumerate(centers):
  p=ij(*pt)
  t=stats(p);assert t
  proj=local(s);angles=rng.uniform(0,2*np.pi,512);dist=np.sqrt(rng.uniform(2000**2,6000**2,512))
  q=ij(*proj(dist*np.cos(angles),dist*np.sin(angles),inverse=True))
  z=[k for k in map(stats,q) if k is not None]
  assert len(z)>=440
  ranks={}
  for key in ['relief','p90p10','max_deg_1','max_deg_2','max_deg_4']:
   ranks[key+'_pctile']=np.mean([r[key]<=t[key]for r in z])*100
  rows.append(dict(site=s,lon=pt[0],lat=pt[1],I=p[0],J=p[1],valid_controls=len(z),**t,**ranks))
 save('rough.csv',rows)
if __name__=='__main__':main()
