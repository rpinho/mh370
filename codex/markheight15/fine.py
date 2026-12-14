from height import *
def probe(n,x,y,row,strict=False):
 tmax=int(float(row['duration']));turn=int(float(row['turn']));s=int(row['sign'])
 rec=next(r for r in raw()if r[0]==tmax and r[1]==turn)
 for ft in [.49,.495,.499,.4999]:
  pp=p.copy()
  for i in range(2):
   pp[302+8*i:306+8*i,2]+=np.array([1,-1,1,-1])*ft*.3048*(-1)**i
  assert abs(np.round(pp[:,2]/.3048)-p[:,2]/.3048).max()<1e-5
  a=np.arange(3600)*.1
  tests=[(0,0,0)] if strict or ft!=.49 else [(0,0,0),(.5,.5,0),(-.5,-.5,0),(.5,-.5,0),(-.5,.5,0)]+[(0,0,j*.002)for j in range(-25,26)if j]
  for da,db,dt in tests:
   q,v=vectors(pp,'pch',a*0+303.5+dt,a,s+a*0)
   v=rotate(v,np.tile([da,db],(len(a),1)))
   d=rotate(np.tile([*rec[3:5],0.],(len(a),1)),a,s)
   z=q-d[:,None,:]
   B,F=np.stack([exact(x,y,z,v,ep)for ep in ('linear','hermite')],1)
   timing=abs(margins(B)).max((0,2,3));E,S=least(F);E[timing>1]=np.inf
   j=E.argmin()
   if E[j]>=6:continue
   spare=min((6-E[j])/3,.01)
   corr=S[j]-spare
   out=dict(id=n,ft=ft,sign=s,angle=a[j],time=303.5+dt,T=tmax,turn=turn,yaw0=da,yaw1=db,common=corr,extra=E[j]+2*spare,ratio=timing[j])
   for u,ep in enumerate(('linear','hermite')):
    for k in (0,1):
     X,Y,_=g.fwd(x,y,np.degrees(np.arctan2(*z[j,k,:2])),norm(z[j,k,:2]))
     b,f=independent(np.array([X]),np.array([Y]),z[j,k,2:3],v[j:j+1,k],k,ep)
     err=[182,-2][k]-f[0]-corr-(1-k)*out['extra']
     assert -28<err<18 and abs(b[0]-B[u,j,k])<1e-6 and abs(f[0]-F[u,j,k])<1e-6
     out[ep+str(k)]=err
   return out
def main():
 lines=read('height');out=[];plain=[]
 for n,x,y in rows():
  z=[r for r in lines if int(r['site'])==n and r['ft']=='0.49'and r['orbit']=='joint']
  best=min(z,key=lambda r:float(r['minimum']))
  if float(best['minimum'])>6.5:continue
  r=probe(n,x,y,best)
  if r:out.append(r)
  if n in (671,674,75,205,206):
   w=probe(n,x,y,best,True)
   if w:plain.append(w)
 save('witness',out);save('plain',plain)
if __name__=='__main__':main()
