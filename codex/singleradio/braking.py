from check import *
a=list(csv.DictReader((outdir/'braking.csv').open()))
assert len({i['id'] for i in a})==len(a)==160
def getv(key):return np.array([float(i[key]) for i in a])
x,y,h,U,V,W,sec,rate,slow=map(getv,'lon lat h east north up sec rate slow'.split())
P=np.array(ecef.transform(x,y,h)).T
G=np.array(ecef.transform(x,y,h*0)).T
n=(P-G)/h[:,None]
e=np.stack([-np.sin(np.deg2rad(x)),np.cos(np.deg2rad(x)),x*0],1)
vel=U[:,None]*e+V[:,None]*np.cross(n,e)
assert np.max(abs(scalar(vel,n)))<1e-6
d,u=calc(P,G,n,vel,W)
ref={z['case']:z for z in csv.DictReader(open('residuals.csv')) if float(z['utc_s'])==T}
with (outdir/'braked.csv').open('w')as fh:
 writer=csv.writer(fh);writer.writerow(['id','us','hz','pass7','pass14','pass19'])
 for j,src in enumerate(a):
  if sec[j]<dt:
   assert abs(float(ref[src['case']]['freq_hz'])-u[j])<.005 and abs(float(ref[src['case']]['delay_us'])-d[j])<.01
  writer.writerow([src['id'],round(d[j],5),round(u[j],5),*[int(abs(d[j])<=58 and abs(u[j])<=m) for m in (7,14,19)]])
for t in np.unique(sec):
 for k in np.unique(slow):
  sel=(sec==t)&(slow==k)
  print(int(t),int(k),'n',sel.sum(),'delay range',*[round(float(fun(d[sel])),3)for fun in [min,max]],'Hz range',*[round(float(fun(u[sel])),3)for fun in [min,max]])
  print('delay',np.sum(sel&(abs(d)<=58)),'Hz',*[np.sum(sel&(abs(u)<=m))for m in (7,14,19)],'both',*[np.sum(sel&(abs(d)<=58)&(abs(u)<=m))for m in (7,14,19)])
