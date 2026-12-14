from cut import *
def stats(x):
 z=x[:,ring].astype(float);bg=np.median(z,axis=1);s=np.median(np.abs(z-bg[:,None]),axis=1)*1.4826
 rr=x.astype(float)-bg[:,None,None]
 c=rr[:,5,5]
 up=rr[:,4,5];down=rr[:,6,5]
 flank=rr[:,5,[4,6]].mean(1)
 return bg,s,c,z.max(1)-bg,up,down,flank
def valid(x,th=100,zmin=20):
 b,s,c,m,up,down,f=stats(x)
 return (c>=th)&(s>0)&(c>=zmin*s)&(m<=.2*c)&(np.maximum(up,down)>=.15*c)&(x[:,5,5]==x[:,3:8,3:8].max((1,2)))
def retrieve():
 q=dict(np.load('panels.npz'))
 return q['meta'],q['name'],q['x'].astype(float),q['r'].astype(float)*1.e9,q['corr']
def nonover(sel,day,i,j,c):
 idx=np.where(sel)[0]
 seen=set();keep=[]
 for n in idx[np.argsort(-c[idx],kind='stable')]:
  xy=(day[n],i[n],j[n])
  if xy in seen:continue
  seen.update((day[n],i[n]+r,j[n]+s) for r in range(-10,11)for s in range(-10,11))
  keep.append(n)
 ok=np.zeros_like(sel);ok[keep]=True
 return ok
def controls():
 rng=np.random.default_rng(60606)
 x=np.round(rng.normal(359,1.7,(4096,11,11)))
 a=x.copy();a[:,5,5]+=200;a[:,6,5]+=80;a[:,5,[4,6]]-=25
 assert valid(a).all()and not valid(x).any()
 assert not valid(np.roll(a,3,axis=1)).any()
 assert np.all(stats(a)[-1]<-15)
 z=a.copy();z[:,5,[4,6]]+=50
 assert valid(z).all() and np.all(stats(z)[-1]>15)
 a=rng.permuted(a,axis=2)
 print('4096 positive and negative sides recovered each. Displaced and blank false 0. Per-row shuffled retained',sum(valid(a)))
def groups(meta,name,x):
 d,i,j,h,mode,moon,ok,lon,lat,view=meta.T
 d=d.astype(int);i=i.astype(int);j=j.astype(int)
 row=i%16;peak=name=='peaks'
 inter=(row>=3)&(row<=12)
 b,s,c,m,up,down,f=stats(x)
 supported=np.maximum(up,down)>=.15*c
 base=peak&inter&(s>0)
 primary=base&valid(x)
 sub={'main':primary,'50to99':base&valid(x,50,10)&(c<100),'15to39':base&valid(x,15,5)&(c<40),'40plus':base&valid(x,40,10),'100noVert':base&(c>=100)&(c>=20*s)&(m<=.2*c),'noIsolation':base&(c>=100)&(c>=20*s)&supported,'allrows':peak&valid(x),'day66':primary&(d==66),'mode9':primary&(mode==9),'mode9near':primary&(abs(mode-9)<=2),'mode9samehalf':primary&(mode==9)&(j<2032),'mode9exact':primary&(mode==9)&(j==1310)&(row==9)&(h==0),'row9':primary&(row==9),'row9HAM0':primary&(row==9)&(h==0),'HAM0':primary&(h==0),'HAM1':primary&(h==1),'down':primary&(down>=up),'up':primary&(down<up),'leftHalf':primary&(j<2032),'rightHalf':primary&(j>=2032),'100to199':primary&(c<200),'200plus':primary&(c>=200),'similarVertical':primary&(down>=.25*c)&(down<=.55*c)&(up<=.15*c),'anchor':name=='anchor','target':name=='target'}
 for day in np.unique(d):sub[f'd{day}']=primary&(d==day)
 for n in range(3,13):sub[f'row_{n}']=primary&(row==n)
 return {k:nonover(z,d,i,j,c) for k,z in sub.items()}
def summary(a,sel):
 x=a[sel].astype(float)
 if len(x)==0:return dict(n=0)
 b,s,c,m,u,d,f=stats(x)
 z=(x-b[:,None,None])/c[:,None,None]
 l=z[:,5,4];r=z[:,5,6];v=f/c
 n=(d>=u)
 other=z[np.arange(len(n)),4+2*n,:][:,[4,6]].mean(1)
 alt=z[:,5,:][:,[2,3,7,8]].mean(1)
 return dict(n=len(c),medC=np.median(c),minF=v.min(),medF=np.median(v),neg=sum(v<0),low=sum(v<=-.125),absLow=sum(f<=-3.5),negBoth=sum((l<0)&(r<0)),lowBoth=sum((l<=-.10)&(r<=-.10)),minL=np.min(l),minR=np.min(r),medL=np.median(l),medR=np.median(r),medDiff=np.median(r-l),medAbsDiff=np.median(abs(r-l)),diagMed=np.median(other),outerMed=np.median(alt),vMin=np.min(np.maximum(u,d)/c),vMed=np.median(np.maximum(u,d)/c),medL2=np.median(z[:,5,3]),medR2=np.median(z[:,5,7]),medL3=np.median(z[:,5,2]),medR3=np.median(z[:,5,8]),medV2=np.median(z[:,[3,7],5].mean(1)),negL=sum(l<0),negR=sum(r<0))
def write(name,rows):
 with open(name+'.csv','w')as fp:
  writer=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(rows)
def main():
 controls()
 meta,name,x,r,p=retrieve();g=groups(meta,name,x)
 row=x-np.median(x[:,:,[0,1,2,8,9,10]],axis=2,keepdims=True)
 results=[];examples=[]
 for k,sel in g.items():
  for typ,a in [('raw',x),('row',row),('C2',r),('pattern',x-p)]:
   h=summary(a,sel)
   results.append(dict(group=k,method=typ,**{q:round(float(v),6)for q,v in h.items()}))
  if k in ['main','anchor','target','mode9','15to39']:
   for ix in np.where(sel)[0]:
    v=x[ix];b=np.median(v[ring]);c=v[5,5]-b
    examples.append(dict(group=k,id=ix,day=int(meta[ix,0]),row=int(meta[ix,1]),col=int(meta[ix,2]),HAM=int(meta[ix,3]),mode=int(meta[ix,4]),lon=meta[ix,7],lat=meta[ix,8],bg=b,center=c,up=v[4,5]-b,down=v[6,5]-b,L=v[5,4]-b,R=v[5,6]-b,fraction=round((v[5,[4,6]].mean()-b)/c,7),f2=round((v[5,[3,7]].mean()-b)/c,7)))
 write('groups',results);write('examples',examples)
 print('included',g['main'].sum(),'raw candidates',sum(name=='peaks'))
if __name__=='__main__':main()
