from shadow import *
def run():
 rows=[]
 for tag in ['DT_FE0152','Web_FE0152']:
  f=Field(tag)
  x,y=np.meshgrid(f.X,f.Y)
  c=(abs(x)<150)&(abs(y)<150)
  xy=np.column_stack((x[c],y[c]))
  for scale in [.603,.574,.586,.624,.651]:
   v=np.array([131,109])*scale; c0=bearing(v)
   values=[]
   for a in range(360):
    center=unit(c0+a)*norm(v);t=xy-center
    u=abs(t@unit(141.1+a));w=abs(t@unit(231.1+a))
    mid=(u<=20)&(w<=5);flanks=(u<=20)&(w>=10)&(w<=20)
    if not f.good[c][mid|flanks].all():continue
    face=f.v[c][mid].mean();bg=f.v[c][flanks].mean();values.append(face-bg)
    if not a:
     row=dict(site=tag,scale=scale,east=round(center[0],1),north=round(center[1],1),n=mid.sum(),face=round(face,3),flank=round(bg,3),diff=round(face-bg,3))
   values=np.array(values)
   rows.append(dict(**row,rotations=len(values),atLeastAsBright=int((values>=values[0]).sum()),atLeastAsDark=int((values<=values[0]).sum())))
 save('wreck',rows)
if __name__=='__main__':run()
