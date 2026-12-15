"""Quantify terrain and old-survey edges from measured bathymetry cells and phase 2 samples."""
from extract import sites
import pyproj, csv,numpy as np
from scipy import ndimage as nd
G=pyproj.Geod(ellps='WGS84')
def table(f,rows):
 with open(f,'w',newline='') as file:
  w=csv.DictWriter(file,list(rows[0]));w.writeheader();w.writerows(rows)
def metrics(lo,la):
 n=len(la)
 dx=G.inv(np.full(n,lo[0]),la,np.full(n,lo[1]),la)[2]
 dy=np.abs(G.inv(np.full(n-1,lo[0]),la[:-1],np.full(n-1,lo[0]),la[1:])[2])
 return dx[:,None],np.r_[dy[0],(dy[1:]+dy[:-1])/2,dy[-1]][:,None]
def slope(z,dx,dy,k=1):
 w=(1,2,1)
 east=sum(w[i+1]*(np.roll(z,(i*k,-k),(0,1))-np.roll(z,(i*k,k),(0,1))) for i in (-1,0,1))/(8*dx*k)
 north=sum(w[i+1]*(np.roll(z,(-k,i*k),(0,1))-np.roll(z,(k,i*k),(0,1))) for i in (-1,0,1))/(8*dy*k)
 out=np.rad2deg(np.arctan(np.hypot(east,north)))
 out[~np.isfinite(z)]=np.nan;out[:k,:]=out[-k:,:]=out[:,:k]=out[:,-k:]=np.nan
 return out
def load(k):
 d=np.load('window_'+k+'.npz')
 lo,la,z,px,ms=[d[q] for q in ('lon','lat','z','pixels','masks')]
 z=z.astype('f8')
 dx,dy=metrics(lo,la)
 sl=slope(z,dx,dy)
 coarse=slope(z,dx,dy,4)
 active=(px[0]>0)|(px[1]>0)|((px[2]>=0)&(px[2]<256)&(px[2]!=0))|(px[3]>0)
 allcov=active|ms.any(axis=0)
 return lo,la,-z,dx,dy,sl,coarse,active,allcov,ms
def quant(a,p):
 a=a[np.isfinite(a)]
 return round(float(np.percentile(a,p)),2) if len(a) else ''
def edge(cov,i,j,dx,dy):
 labs,n=nd.label(~cov)
 target=labs[j,i]
 if not target:return ('inside',0,0,0)
 shared=np.any(np.r_[labs[0],labs[-1],labs[:,0],labs[:,-1]]==target)
 ang=np.deg2rad(np.arange(0,360,5.))[:,None]
 radii=np.arange(0,20100,60)[None,:]
 ii=np.rint(i+np.sin(ang)*radii/dx).astype(int)
 jj=np.rint(j-np.cos(ang)*radii/dy).astype(int)
 rays=cov[jj,ii]
 return ('open' if shared else 'closed',*[int(np.sum(~rays[:,radii[0]<=r].any(axis=1))) for r in (5000,10000,20000)])
def analysis():
 rows=[];areas=[];edges=[]
 for k in ('A','W','SE'):
  lo,la,z,dx,dy,sl,co,active,cov,ms=load(k)
  pts={'A':{s:sites[s] for s in ('A','B','C')},'W':{'W':sites['W']},'SE':{'SE':sites['SE']}}[k]
  for d,a in zip(('N','E','S','W'),(0,90,180,270)):
   pts[k+'_'+d]=G.fwd(*sites[k],a,10000)[:2]
  for name,(x,y) in pts.items():
   j=int(np.argmin(abs(la-y)));i=int(np.argmin(abs(lo-x)))
   tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',always_xy=True)
   X,Y=tr.transform(*np.meshgrid(lo,la))
   R=np.hypot(X,Y)
   def near(c):
    return round(float(R[c].min()/1000),3) if c.any() else ''
   rec=dict(site=name,lon=round(x,6),lat=round(y,6),cell_offset_m=round(float(R[j,i]),2),dx_m=round(float(dx[j,0]),2),dy_m=round(float(dy[j,0]),2),depth_m=quant(z[j:j+1,i:i+1],50),horn_deg=quant(sl[j:j+1,i:i+1],50),coarse_deg=quant(co[j:j+1,i:i+1],50),phase2_km=near(active),plusWFS_km=near(cov),DT_km=near(ms[0]),DH_km=near(ms[1]),PH_km=near(ms[2]))
   rows.append(rec);print(rec)
   for radius in (500,1000,2000,5000,10000,20000):
    ok=R<=radius
    cell=sl[ok]
    v=cell[np.isfinite(cell)]
    base=z[ok];base=base[np.isfinite(base)]
    def median(mask):return quant(sl[mask&ok],50)
    areas.append(dict(site=name,radius_m=radius,n=len(cell),n_depth=len(base),n_slope=len(v),min_depth=quant(base,0),max_depth=quant(base,100),relief_m=round(float(base.max()-base.min()),1) if len(base) else '',p50=quant(v,50),p95=quant(v,95),maximum=quant(v,100),gt10_pct=round(float((v>10).mean()*100),1) if len(v) else '',coarse_p50=quant(co[ok],50),coarse_p95=quant(co[ok],95),phase2_pct=round(float(active[ok].mean()*100),2),phase2plus_pct=round(float(cov[ok].mean()*100),2),covered_p50=median(cov),blank_p50=median(~cov)))
   if name in sites:
    for label,c in [('image',active),('plusWFS',cov)]:
     state,n5,n10,n20=edge(c,i,j,dx[j,0],dy[j,0])
     edges.append(dict(site=name,layer=label,connection=state,open5=n5,open10=n10,open20=n20));print(edges[-1])
 table('sites.csv',rows);table('terrain.csv',areas);table('edges.csv',edges)
if __name__=='__main__':analysis()
