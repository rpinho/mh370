"""Inspect FD0078 at 300 m with one-pixel sensitivity, edge support and nearby comparisons."""
from figures import *
def chart():
 n='FD0078'
 dt,au,dh=[crop(n,raster(i)) for i in (1,0,2)]
 z,ok,X,Y=dt;dist=np.hypot(X,Y[:,None]);a,ao,x,y=au
 D=np.hypot(x,y[:,None]);I=np.unravel_index(np.argmin(np.where(ao,D,np.inf)),D.shape)
 print('nearest AUV',D[I],x[I[1]],y[I[0]])
 for rad in (250,300,350,400,500):
  print(rad,np.sum(ao&(D<=rad)),np.sum(D<=rad),np.mean(ao[D<=rad]),z[dist<=rad].min())
 # Gaussian relative responses to 0, 5, 10, 20 m scales against 40 m local background.
 rows=[]
 for scale in (0,5,10,20):
  G=lambda q:nd.gaussian_filter(z,[q/(Y[0]-Y[1]),q/(X[1]-X[0])])
  score=G(40)-G(scale)
  valid=ok&(nd.distance_transform_edt(ok,sampling=(Y[0]-Y[1],X[1]-X[0]))>100)
  m=np.median(score[valid]);s=1.4826*np.median(abs(score[valid]-m))
  score=(score-m)/s
  peaks=(nd.maximum_filter(score,size=5)==score)&valid
  for center,cx,cy in centers(n):
   rr=np.hypot(X-cx,Y[:,None]-cy)
   for rad in (100,250,300):
    zone=rr<=rad;mask=peaks&zone
    if ok[zone].mean()<.95:continue
    j,k=np.unravel_index(np.argmax(np.where(zone,score,-np.inf)),z.shape)
    row=dict(scale=scale,radius=rad,center=center,max_score=round(score[j,k],2),peak_east=round(X[k]-cx,1),peak_north=round(Y[j]-cy,1),value=int(z[j,k]),above3=np.sum(mask&(score>=3)),above4=np.sum(mask&(score>=4)),above5=np.sum(mask&(score>=5)))
    rows.append(row)
 save('fd0078',rows)
 for t in (2,2.5,3,4,5):
  for layer,c in [('DT',dt),('AUV',au)]:
   p,b,paired,s=scores(*c,t)
   print(layer,t,'100,250,300,350,400',[(sum(np.linalg.norm(p,axis=1)<=r),sum(np.linalg.norm(b,axis=1)<=r)) for r in (100,250,300,350,400)])
 fig,axes=plt.subplots(2,3,figsize=(11,8.3),dpi=115)
 fig.subplots_adjust(left=.025,right=.975,bottom=.072,top=.87,hspace=.18,wspace=.035)
 for col,(center,cx,cy) in enumerate([list(centers(n))[2],list(centers(n))[0],list(centers(n))[3]]):
  draw(axes[0,col],dt,cx,cy,r=350,stretch=(130,245))
  axes[0,col].set_title(['−600 m','FD0078','+600 m'][col],fontsize=11,weight='bold')
  draw(axes[1,col],au,cx,cy,r=350,stretch=(130,245))
  for ax in axes[:,col]:ax.add_patch(Circle((0,0),300,fill=False,ls='--',lw=1,color='#fcac41'))
 fig.text(.04,.945,'FD0078    /    Where the two mosaics overlap',fontsize=18,weight='bold',color='#153b4a')
 fig.text(.04,.909,'Deep Tow above, AUV below. Orange circles have a 300 m radius. Cyan bars span 100 m.',fontsize=11)
 fig.text(.04,.026,'North up. Fixed stretch 130–245. Blue marks no positive display value. GA / AusSeabed, 2018, CC BY 4.0.',fontsize=10)
 fig.savefig('fd0078.png')
if __name__=='__main__':chart()
