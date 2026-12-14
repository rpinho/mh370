from stress import *
def calc():
 out=[]
 with rasterio.open(root/'records/grid.tif') as src:
  for name,x,y,r in targets():
   a,c,steps=sample(src,x,y)
   # Native cells, no interpolation. Compare to all clipped circular fits
   # and a gridded ±half-cell displacement in 9 positions.
   ref=next(src.sample([proj.transform(x,y)]))[0]
   assert a[tuple(np.rint(c).astype(int))]==ref
   row={'id':name}
   for radius in [250,500]:
    fit=np.array([plane(a,c+[dr,dc],steps,None,radius) for dr in (0,-.5,.5) for dc in (0,-.5,.5)])
    row.update({f'n{radius}':int(fit[0,0]),f'span{radius}':fit[0,2],f'native_deg{radius}':fit[0,1],f'min_deg{radius}':fit[:,1].min(),f'max_deg{radius}':fit[:,1].max()})
   for azimuth,side in [(0,'north'),(180,'south'),(90,'east'),(270,'west')]:
    dx,dy,_=g.fwd(x,y,azimuth,500)
    pt=np.array((~src.transform)*proj.transform(dx,dy))[::-1]-.5
    k,j=src.index(*proj.transform(x,y))
    q=src.read(1,window=Window(j-9,k-9,19,19),masked=True).astype(float).filled(np.nan)
    row[side+'_500']=round(float(interp(q,(pt-[k-9,j-9])[None,:],0)[0]),2)
   # Conservative reciprocal test treating model changes as systematic, not random.
   out.append(row)
 write('native.csv',out)
 # Geodesic paired check, including denser sampling for interpolation sensitivity.
 pairs=[]
 with rasterio.open(root/'records/grid.tif') as src:
  for p,q in combinations(targets(),2):
   a,b,d=g.inv(*p[1:3],*q[1:3])
   if not 500<=d<=1000:continue
   values=[]
   for pt,az in [(p,a),(q,b)]:
    _,x,y,_=pt
    m=4097
    fraction=np.linspace(0,1,m)
    lon,lat,_=g.fwd(np.full(m,x),np.full(m,y),np.full(m,az),d/2*fraction)
    xx,yy=proj.transform(lon,lat)
    k,j=src.index(*proj.transform(x,y))
    rr=(yy-src.transform.f)/src.transform.e-.5-k+9
    cc=(xx-src.transform.c)/src.transform.a-.5-j+9
    raw=src.read(1,window=Window(j-9,k-9,19,19),masked=True).astype(float).filled(np.nan)
    values.append(np.array([critical(interp(raw,np.c_[rr,cc]+shift,method)) for shift in [(0,0),(-.5,0),(.5,0),(0,-.5),(0,.5)] for method in (0,1,2)]))
   both=np.minimum(*values)
   pairs.append(dict(first=p[0],second=q[0],max_both=round(both.max(),4),both20=int((both>20).sum()),both40=int((both>40).sum()),both80=int((both>80).sum())))
 write('dense.csv',pairs)
if __name__=='__main__':calc()
