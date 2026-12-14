from regression import *
def test():
 d=np.load('apr.npz')
 assert (d['q']==0).all()and np.max(abs(d['errors']))<3e-5
 X=d['x'][:,::-1].astype(float);Y=d['r'].astype(float)*1e9
 t=np.load('data.npz')['HGS'][54,::-1].astype(float)
 print('April raw counts >4095',np.count_nonzero(X>4095),'nonfinite',np.count_nonzero(~np.isfinite(Y)))
 for h in [0,1]:
  w=(d['h']==h)
  Xh=X[w];Yh=Y[w]
  clean=((Xh<=4095)&(Xh>=0)).all(axis=(1,2))
  print('scans excluded invalid',np.count_nonzero(~clean))
  Xh=Xh[clean];Yh=Yh[clean]
  for z in [0,1,None]:
   train=np.arange(len(Xh))%2==z if z is not None else np.ones(len(Xh),bool)
   pred=~train if z is not None else train
   m,b=fit(Xh[train],Yh[train]);err=np.abs(m*Xh[pred]+b-Yh[pred]);print(h,z,'held-out'if z is not None else 'all','n',err.size,'absolute errors med,99,max',np.percentile(err,[50,99,100]),'over 1e-4',np.count_nonzero(err>1e-4))
   print('focus errors all rows ±5 cols',np.percentile(err[:,:,45:56],[50,99,100]))
   assert err.max()<1e-4
   if h==0:
    w=m*t+b
    v=w[4:15,45:56];q=(np.max(abs(np.mgrid[-5:6,-5:6]),axis=0)>=3)
    bg=np.median(v[q]);scale=np.median(abs(v[q]-bg))*1.4826
    print('counterfactual Mar7 using Apr24 slope/intercept',w[9:11,49:52])
    print('bg,scale,center and lower and fmean z',np.round([bg,scale,(w[9,50]-bg)/scale,(w[10,50]-bg)/scale,(w[9,[49,51]].mean()-bg)/scale],6))
    if z==None:
     lo=Xh.min(axis=0);hi=Xh.max(axis=0)
     bad=(t<lo)|(t>hi)
     print('in training range of April counts',np.count_nonzero(~bad[4:15,45:56]),'of 121')
     print("threshold levels excess fraction fmean",round((w[10,50]-bg)/(w[9,50]-bg),6),round((w[9,[49,51]].mean()-bg)/(w[9,50]-bg),6))
     print('bounds',lo[9:11,49:52],hi[9:11,49:52])
     print('gain',m[9:11,49:52],'offset',-b[9:11,49:52]/m[9:11,49:52])
     print('wrong row, col, time abs >.01',*[np.mean(abs(x*m+b-Yh)>.01) for x in [Xh[:,::-1],np.roll(Xh,1,axis=2),np.roll(Xh,1,axis=0)]])
if __name__=='__main__':test()
