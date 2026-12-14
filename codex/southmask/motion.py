from survey import g,seed,arc
points=seed()
rows=[]
for h in [11582.4,6000,2000,0]:
 for off in (0,-63,63):
  shifts=[]
  for tag,lon,lat,height,delay in points:
   if tag=='core' and h==height and off==delay:
    ref=next(x for w,x,y,b,c in points if w==tag and y==lat and b==11582.4 and c==0)
    shifts.append(g.inv(ref,lat,lon,lat)[2]/1000*(1 if lon>ref else -1))
  rows.append(dict(height=h,offset=off,east_shift_min_km=min(shifts),east_shift_max_km=max(shifts)))
arc.out('motion',rows)
