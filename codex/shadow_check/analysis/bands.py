from shadow import *
def measure(f,center,d):
 i=abs(f.X-center[0])<=45
 j=abs(f.Y-center[1])<=45
 x,y=np.meshgrid(f.X[i]-center[0],f.Y[j]-center[1])
 uv=np.stack((x,y),axis=-1)
 q=uv@unit(d);r=abs(uv@unit(d+90))
 return q,r,f.v[np.ix_(j,i)],f.good[np.ix_(j,i)]
def run():
 rows=[]
 for tag in ['DT_FE0086','DT_FE0152','DT_FE0150','AUV_FS0056']:
  f=Field(tag);w=Field('Web_'+tag.split('_')[1]);g=Group(f)
  for i,p in enumerate(g.dark):
   for a in [90,0]:
    for lo,hi in [(10,30),(5,15),(15,35)]:
     row=dict(site=tag,id=i+1,offset=a,near=lo,far=hi)
     for prefix,im in [('native',f),('map',w)]:
      t,r,v,good=measure(im,p.center,f.h+a)
      b=(abs(t)>=lo)&(abs(t)<=hi)&(r<=5)&good
      pos=v[b&(t>0)];neg=v[b&(t<0)]
      assert min(len(pos),len(neg))>=1
      row.update({prefix+'P':round(pos.mean(),2),prefix+'M':round(neg.mean(),2),prefix+'D':round(pos.mean()-neg.mean(),2)})
     rows.append(row)
 save('bands',rows)
if __name__=='__main__':run()
