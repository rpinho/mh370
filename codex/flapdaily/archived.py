from daily import *
def read(p):
 d=pdf.open(p)
 assert '2014/1475' in d[0].get_text()
 objs=' '.join(d.xref_object(x)for x in range(1,d.xref_length()))
 assert 'WGS_1984' in objs
 def arr(key):
  return np.fromstring(re.search('/'+key+r'\s*\[([^\]]+)\]',objs)[1],sep=' ')
 pts=arr('GPTS').reshape(4,2)
 b=arr('BBox')
 x,y,X,Y=b;y,Y=d[0].rect.height-y,d[0].rect.height-Y
 s=(X-x)/np.ptp(pts[:,1]);v=(Y-y)/np.ptp(pts[:,0])
 ax=np.array([[s,x-s*pts[:,1].min()],[-v,y+v*pts[:,0].max()]])
 tickx=[];ticky=[]
 for g in d[0].get_drawings():
  a,b,c,e=g['rect']
  if e-b>350 and c-a<1:tickx.append(a)
  if e-b<1 and c-a>500:ticky.append(b)
 tickx=np.sort(tickx);ticky=np.sort(ticky)
 assert len(tickx)==3
 assert len(ticky) in [2,3]
 dx=np.max(abs(tickx-(s*np.array([80,100,120])+ax[0,1])))
 dy=np.max(abs(ticky-(v*np.linspace(20,40,len(ticky))+ax[1,1])))
 assert max(dx,dy)<1
 rr=3
 M=d[0].get_pixmap(matrix=pdf.Matrix(rr,rr))
 a=np.frombuffer(M.samples,'u1').reshape(M.height,M.width,3)
 return d,ax*rr+[[0,-.5],[0,-.5]],a,dx,dy
def crop(ax,r):
 a=np.rint(np.array([[r[0],r[3]],[r[2],r[1]]])*ax[:,0]+ax[:,1]).astype(int)
 (x,y),(u,v)=a
 return np.s_[y:v,x:u],x,y
def planned(p):
 d,ax,a,dx,dy=read(p)
 assert 'PLANNED SEARCH AREA' in d[0].get_text().upper()
 reg,x,y=crop(ax,(90,-36,106,-25))
 r,g,b=a[reg].astype(float).transpose(2,0,1)
 m=(r>b+12)&(g>b+12)&(r>130)
 L,n=nd.label(nd.binary_opening(nd.binary_closing(m,np.ones((8,8))),np.ones((24,24))))
 q=nd.binary_fill_holes(L==np.argmax(np.bincount(L.ravel())[1:])+1)
 z=geo(q,ax,x,y)
 print(p.name,np.round(z.bounds,3),round(area(z)),dx,dy)
 return z,dx,dy
if __name__=='__main__':
 for f in Path('raw').glob('2014*close*.pdf'):planned(f)
