from measure import *
def run():
 y=np.load('mode9.npz');x=y['x'].astype(float)
 t,i,j,h,sea,lon,lat=y['meta'].T
 assert np.all(lut[j.astype(int)]==9)
 row=i%16;inter=(row>=3)&(row<=12)
 b,s,c,m,up,d,f=stats(x)
 prim=valid(x)&inter
 groups=[]
 for zone,z in [('water',sea==1),('rest',sea==0)]:
  for kind,q in [('main',prim),('low',valid(x,40,10)&inter),('weak',valid(x,15,5)&inter),('raw100',(s>0)&(c>=100)&(c>=20*s)&(m<=.2*c)&inter),('nearBright',(s>0)&(c>=100)&(c>=20*s)&inter),('allHeight',valid(x))]:
   sel=z&q
   ids=nonover(sel,t,i,j,c)
   sm=summary(x,ids)
   print(zone,kind,'n',sum(ids),'exact',sum(ids&(row==9)&(j==1310)&(h==0)),'same row/HAM',sum(ids&(row==9)&(h==0)),'f min med',sm.get('minF'),sm.get('medF'),'low',sm.get('low'))
   for k in np.where(ids)[0]:
    groups.append(dict(zone=zone,selection=kind,slot=int(t[k]),row=int(i[k]),col=int(j[k]),ham=int(h[k]),lon=lon[k],lat=lat[k],DN=c[k],flankDN=f[k],left=x[k,5,4]-b[k],right=x[k,5,6]-b[k],fraction=f[k]/c[k]))
 write('mode9',groups)
if __name__=='__main__':run()
