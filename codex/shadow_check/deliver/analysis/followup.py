"""Post hoc checks responding to inverted shades between products."""
from shadow import *
def coincide(f,w):
 x,y=np.meshgrid(w.X,w.Y);r=np.hypot(x,y)
 def coeff(a,b):return round(float(np.corrcoef(a,b)[0,1]),4)
 out=[];detail=[]
 cols=(x-f.X[0])/f.px[0];rows=(f.Y[0]-y)/f.px[1]
 for radius in [100,150]:
  mask=(r<=radius)&w.good
  i,j=rows[mask],cols[mask]
  raw=nd.map_coordinates(f.raw,[i,j],order=1)
  v=nd.map_coordinates(f.v,[i,j],order=1)
  out.append(dict(site=f.tag,radius=radius,n=len(i),raw=coeff(w.raw[mask],raw),residual=coeff(w.v[mask],v)))
 # Annulus fit for map shifts, independent of central disk
 mask=(r>100)&(r<220)&w.good
 i,j=rows[mask],cols[mask]
 shifts=[(sx,sy) for sx in range(-10,11,2) for sy in range(-10,11,2)]
 def shifted(sx,sy):
  a=nd.map_coordinates(f.v,[i+sy/f.px[1],j-sx/f.px[0]],order=1)
  return coeff(w.v[mask],a)
 coefs=[shifted(*s) for s in shifts]
 sx,sy=shifts[np.argmax(np.abs(coefs))]
 pos=np.array([p.peak for p in w.patches(3,2)]).reshape(-1,2)
 for k,p in enumerate(Group(f).dark):
  q=np.hypot(x-p.peak[0],y-p.peak[1])<=10
  vals=w.v[q&w.good]
  detail.append(dict(site=f.tag,id=k+1,n=len(vals),maxWeb10=round(vals.max(),2),minWeb10=round(vals.min(),2),nearestWebPeak=round(norm(pos-p.peak).min(),2) if len(pos) else '',afterFit=round(norm(pos-p.peak-[sx,sy]).min(),2) if len(pos) else ''))
 return out,detail,dict(site=f.tag,annulus=len(i),raw=shifted(0,0),shiftX=sx,shiftY=sy,fit=shifted(sx,sy))
def fan(f):
 g=Group(f)
 rows=[]
 for i,p in enumerate(g.dark):
  X,Y=np.meshgrid(f.X-p.center[0],f.Y-p.center[1])
  theta=np.rad2deg(np.arctan2(X,Y))%360
  r=np.hypot(X,Y)
  for angle in (90,270,0,180):
   a=(angle+f.h)%360
   m=(r>=5)&(r<=35)&f.good&(delta(a,theta)<=30)
   if not m.any():continue
   j,k=np.unravel_index(np.argmax(np.where(m,f.v,-np.inf)),m.shape)
   rows.append(dict(site=f.tag,id=i+1,angle=angle,az=round(a,2),pixels=m.sum(),best=round(f.v[j,k],2),r=round(r[j,k],2),above3=(f.v[m]>=3).sum(),median=round(np.median(f.v[m]),2)))
 return rows
def targets():
 extra=json.loads(Path('data/bright.json').read_text())
 manifest.update(extra)
 rows=[]
 for tag in extra:
  raw,x,y=load(tag)
  if raw.max()==0:continue
  f=Field(tag)
  R=np.hypot(x,y[:,None])
  for r in [25,50]:
   good=(R<=r)&f.good
   if not good.any():continue
   v=f.v[good]
   ok=min(x[-1],-x[0],y[0],-y[-1])>=r and f.good[R<=r].all()
   row=dict(site=tag,radius=r,complete=int(ok),n=len(v),maxBright=round(v.max(),2),maxDark=round(-v.min(),2),stronger='bright' if v.max()>-v.min() else 'dark')
   for sign,name in [(1,'Bright'),(-1,'Dark')]:
    pts=np.array([p.peak for p in f.patches(3*sign,2)]).reshape(-1,2)
    d=norm(pts)
    row[name]=round(d.min(),2) if len(d) and d.min()<=r else ''
   rows.append(row)
 return rows
def run():
 out=[];detail=[];shifts=[];profs=[]
 for tag in ['DT_FE0086','DT_FE0152','DT_FE0150','AUV_FS0056','DT_FS0056']:
  f=Field(tag);w=Field('Web_'+tag.split('_')[1])
  a,b,c=coincide(f,w)
  out+=a;detail+=b;shifts.append(c)
  profs+=fan(f)
 save('overlap',out);save('profiles',profs);save('correspondence',detail);save('offset',shifts)
 save('descriptions',targets())
if __name__=='__main__':run()
