from blank import *
z=np.load('blank.npz')
left,top,sx,sy=z['ref'][:4]
x=left+sx*(z['j']+.5);y=top-sy*(z['i']+.5)
pins=[r for r in read(root/'contacts'/'catalog.csv') if r['source']=='catalog']
assert len(pins)==43 and len({r['id']for r in pins})==43
out=[]
for c in np.unique(z['ids']):
 q=z['ids']==c
 X,Y=x[q],y[q]
 l=[]
 for r in pins:
  a,b=float(r['lon']),float(r['lat'])
  d=g.inv(X,Y,np.full_like(X,a),np.full_like(Y,b))[2]
  v=2*6371000*np.arcsin(np.sqrt(np.sin(np.radians(Y-b)/2)**2+np.cos(np.radians(Y))*np.cos(np.radians(b))*np.sin(np.radians(X-a)/2)**2))
  assert np.max(abs(v/d-1))<.006
  k=d.argmin()
  l.append(dict(group=c,id=r['id'],distance_km=round(d[k]/1000,4),sphere_km=round(v.min()/1000,4),x=round(X[k],8),y=round(Y[k],8),recorded_line=r['source_line'],date=r['date_as_listed'],reacquisition=r['reacquisition']))
 l.sort(key=lambda u:u['distance_km'])
 assert l[0]['id']==min(l,key=lambda u:u['sphere_km'])['id']
 print(l[0]);out+=l
write('nearest',out)
