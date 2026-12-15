"""No network. All bearings clockwise from north, position east/north metres."""
from pathlib import Path
import json, hashlib, csv, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial.distance import cdist
from scipy.optimize import linear_sum_assignment
from dataclasses import dataclass
from functools import cached_property
os.chdir(Path(__file__).resolve().parent)
manifest=json.loads(Path('data/manifest.json').read_text())
def save(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)
def load(tag):
 m=manifest[tag];p=Path('data')/m['file']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha']
 if p.suffix=='.npz':
  with np.load(p) as f:return f['z'].astype(float),f['X'],f['Y']
 im=Image.open(p);z=np.asarray(im.convert('L'),dtype=float)
 alpha=np.asarray(im.convert('RGBA'))[:,:,3]
 z[alpha==0]=0
 # Ellipsoid radii for Web Mercator spacing at center.
 phi=np.deg2rad(m['lat']);r=6378137.;e=1-(1-1/298.257223563)**2
 a=1-e*np.sin(phi)**2
 sx=r*np.cos(phi)/np.sqrt(a);sy=r*(1-e)/a**1.5
 u=(np.arange(256)+.5)/256
 X=((u+m['col'])*2*np.pi/32768-np.pi-np.deg2rad(m['lon']))*sx
 Y=(np.arctan(np.sinh(np.pi-(u+m['row'])*2*np.pi/32768))-phi)*sy
 return z,X,Y
def unit(b):
 t=np.deg2rad(b)
 return np.stack([np.sin(t),np.cos(t)],axis=-1)
def bearing(a):
 return np.rad2deg(np.arctan2(a[...,0],a[...,1]))%360
def delta(a,b):
 return abs((a-b+180)%360-180)
def norm(v):
 return np.linalg.norm(v,axis=-1)
@dataclass
class Patch:
 peak: np.ndarray
 points: np.ndarray
 strength: float
 @cached_property
 def center(self):return self.points.mean(axis=0)
 @cached_property
 def seam(self):return abs(self.peak@unit(49+90)+27)
 def shape(self,angle,px):
  # Geometric spans including the footprint of end pixels.
  uv=unit(np.array([angle,angle+90]))
  width=np.ptp(self.points@uv.T,axis=0)+abs(uv)@px
  vals,vec=np.linalg.eigh(np.cov(self.points.T)) if len(self.points)>1 else (np.zeros(2),np.eye(2))
  # Include uniform pixel footprint variance for finite axis ratio.
  cov=(vec*vals)@vec.T+np.diag(px**2/12)
  s,e=np.linalg.eigh(cov)
  return width,np.sqrt(s[-1]/s[0]),bearing(e[:,-1])%180
class Field:
 def __init__(self,tag,z=None):
  self.tag=tag
  self.meta=manifest[tag]['meta']
  raw,self.X,self.Y=load(tag)
  self.raw=raw if z is None else z
  self.h=self.meta['HEADING_D']
  self.px=np.array([self.X[1]-self.X[0],self.Y[0]-self.Y[1]])
  ok=self.raw>0
  G=lambda a:nd.gaussian_filter(a.astype(float),25/self.px[::-1])
  sup=G(ok)
  self.good=ok&(sup>.95)
  r=self.raw-G(ok*self.raw)/np.maximum(1.e-9,sup)
  m=np.median(r[self.good])
  self.s=1.4826*np.median(np.abs(r[self.good]-m))
  assert self.s>0
  self.v=(r-m)/self.s
  radius=np.hypot(self.X,self.Y[:,None])
  self.complete=bool(min(self.X[-1],-self.X[0],self.Y[0],-self.Y[-1])>=150 and self.good[radius<=150].all())
  self.cache={}
 def patches(self,threshold,minimum):
  key=(threshold,minimum)
  if key not in self.cache:
   value=self.v*np.sign(threshold)
   labels,n=nd.label(self.good&(value>=abs(threshold)),np.ones((3,3)))
   size=np.bincount(labels.ravel());ids=np.flatnonzero((size>=minimum)&(size<=50)&(np.arange(len(size))>0))
   if len(ids):
    iy,ix=np.array(nd.maximum_position(value,labels,ids)).reshape(-1,2).T
    coords=np.column_stack([self.X[ix],self.Y[iy]])
    parts=nd.find_objects(labels)
    out=[];used=np.zeros(len(ids),bool)
    for i in np.argsort(-value[iy,ix],kind='stable'):
     if used[i]:continue
     used|=norm(coords-coords[i])<=20
     a,b=parts[ids[i]-1];y,x=np.nonzero(labels[a,b]==ids[i])
     points=np.column_stack([self.X[b.start+x],self.Y[a.start+y]])
     out.append(Patch(coords[i],points,float(value[iy[i],ix[i]])))
    self.cache[key]=out
   else:self.cache[key]=[]
  return self.cache[key]
def match(ok,dist):
 if not ok.any():return []
 u,v=linear_sum_assignment(np.where(ok,dist,1.e6))
 return [(int(i),int(j)) for i,j in zip(u,v) if ok[i,j]]
class Group:
 def __init__(self,f,center=np.zeros(2),dark=4,bright=3,reverse=False,relax=False):
  self.field=f;self.c=center
  pol=-1 if reverse else 1
  self.dark=[p for p in f.patches(-pol*dark,2) if norm(p.peak-center)<=100]
  self.bright=[p for p in f.patches(pol*bright,1 if relax else 2) if norm(p.peak-center)<=150]
  self.cone=60 if relax else 30
  self.limit=20 if relax else 12
  d=np.array([p.center for p in self.dark]).reshape(-1,2)
  b=np.array([p.center for p in self.bright]).reshape(-1,2)
  self.v=d[:,None,:]-b[None,:,:]
  self.dist=norm(self.v);self.bearing=bearing(self.v)
  self.gap=np.array([[cdist(p.points,q.points).min() for q in self.bright] for p in self.dark]).reshape(self.dist.shape)
  self.close=(self.gap<=self.limit)&(self.dist<=50)
  self.offsets={(i,j):(self.dark[i].points[:,None,:]-self.bright[j].points).reshape(-1,2) for i,j in zip(*np.where(self.close))}
 def possible(self,a):
  v=self.v@unit(a)
  ok=self.close&(delta(self.bearing,a)<=self.cone)&(v>=4)&(v<=45)
  for i,j in zip(*np.where(ok)):
   ok[i,j]=np.min(abs(self.offsets[i,j]@unit(a+90)))<=7.5
  return ok
 def pairs(self,a,mode='all'):
  ok=self.possible(a)
  if mode=='central':
   for i,p in enumerate(self.dark):
    if norm(p.peak-self.c)>50:ok[i]=False
   for j,p in enumerate(self.bright):
    if norm(p.peak-self.c)>50:ok[:,j]=False
  if mode=='off':
   for i,p in enumerate(self.dark):
    if p.seam<=30:ok[i]=False
  return match(ok,self.dist)
 def summary(self,scan=True):
  angles=(self.field.h+90+90*np.arange(4))%360
  k=[len(self.pairs(a)) for a in angles]
  central=[len(self.pairs(a,'central')) for a in angles[::2]]
  target=self.field.tag=='DT_FE0086' and not self.c.any()
  off=[len(self.pairs(a,'off')) for a in angles[::2]] if target else ['','']
  if scan:
   ct=np.array([len(self.pairs(a)) for a in range(360)])
   alt=np.maximum(ct[:180],ct[180:])
  return dict(dark=len(self.dark),bright=len(self.bright),near=len(match(self.close,self.dist)),starboard=k[0],port=k[2],cross=max(k[0],k[2]),central=max(central),parallel=max(k[1],k[3]),starboard_off=off[0],port_off=off[1],best=int(ct.max()) if scan else '',bestFirst=int(ct.argmax()) if scan and ct.max() else '',axesGE=int((alt>=max(k[0],k[2])).sum()) if scan else '',axes3=int((alt>=3).sum()) if scan else '')
def comparisons(f):
 for a in [0,90]:
  for d in [-900,-600,600,900]:
   yield ('along' if not a else 'across')+str(d),unit(f.h+a)*d
def settings():
 return dict(primary={},equal4=dict(bright=4),equal3=dict(bright=3,dark=3),equal2p5=dict(bright=2.5,dark=2.5),inverse=dict(reverse=True),relaxed=dict(relax=True))
def compare(f):
 w=Field('Web_FE0086');d=np.hypot(w.X,w.Y[:,None])
 X,Y=np.meshgrid(w.X,w.Y)
 x=(X-f.X[0])/f.px[0];y=(f.Y[0]-Y)/f.px[1]
 raw=nd.map_coordinates(f.raw,[y,x],order=1);res=nd.map_coordinates(f.v,[y,x],order=1)
 out=[]
 for r in [100,150,200]:
  q=(d<=r)&w.good&(raw>0)
  out.append(dict(radius=r,cells=q.sum(),raw=round(np.corrcoef(w.raw[q],raw[q])[0,1],5),residual=round(np.corrcoef(w.v[q],res[q])[0,1],5)))
 save('polarity',out)
def report():
 records=[];sens=[];peaks=[];pairs=[]
 for tag in manifest:
  f=Field(tag)
  for k,kw in settings().items():
   g=Group(f,**kw)
   row=dict(site=tag,complete=int(f.complete),heading=round(f.h,3),mad=round(f.s,3),**g.summary())
   sens.append(dict(setting=k,**row))
   if k!='primary':continue
   records.append(row)
   a=(f.h+90)%360
   for i,p in enumerate(g.dark):
    widths,ratio,az=p.shape(a,f.px)
    H=f.meta['FISH_HEIGH'];R=f.meta['RANGE_CONT']
    h=H*widths[0]/(R+widths[0]) if R else np.nan
    hs=H*widths[0]/(np.sqrt(R**2-H**2)+widths[0]) if R>H else np.nan
    j=int(g.dist[i].argmin()) if len(g.bright) else None
    _,ix=np.nonzero(g.close[i:i+1])
    p1=g.possible(a)[i];p2=g.possible(a+180)[i]
    peaks.append(dict(site=tag,id=i+1,east=round(p.peak[0],2),north=round(p.peak[1],2),n=len(p.points),units=round(p.strength,2),seam=round(p.seam,2) if tag=='DT_FE0086' else '',look_span=round(widths[0],2),along_span=round(widths[1],2),axis_ratio=round(ratio,2),axis=round(az,1),abserr=round(min(delta(az,a),delta(az,a+180)),1),h_ground=round(h,2),h_slant=round(hs,2),nearest=round(g.dist[i,j],2) if j is not None else '',within=len(ix),starboard=p1.sum(),port=p2.sum()))
    for j,q in enumerate(g.bright):
     if g.dist[i,j]>60:continue
     pairs.append(dict(site=tag,dark=i+1,bright=j+1,brightE=round(q.peak[0],2),brightN=round(q.peak[1],2),n=len(q.points),units=round(q.strength,2),distance=round(g.dist[i,j],2),gap=round(g.gap[i,j],2),bearing=round(g.bearing[i,j],1),err=round(min(delta(g.bearing[i,j],a),delta(g.bearing[i,j],a+180)),1),starboard=int(p1[j]),port=int(p2[j])))
 save('sites',records);save('sensitivity',sens);save('peaks',peaks);save('pairs',pairs)
 f=Field('DT_FE0086');compare(f)
 save('controls',[dict(window=k,east=round(c[0],2),north=round(c[1],2),**Group(f,c).summary()) for k,c in comparisons(f)])
if __name__=='__main__':report()
