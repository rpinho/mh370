from spectra import *
def run():
 x=cube()
 Y,_,C,N,t=summary(x)
 J=(yr>=2011)&(yr<=2017)&(yr!=2014)
 U=np.nanmedian(t,axis=-1)
 models=[('fixed_six',Y,Y[J]),('allow16tiles',U,U),('R2022.0',Y[:18],Y[:18])]
 out=[]
 for label,values,controls in models:
  m,s=baseline(controls);Z=(values-m)/s
  h,c,p=calculate(Z)
  for i,y in enumerate(yr[:len(h)]):
   if not np.isfinite(h[i]):continue
   row=dict(method=label,year=y,H=h[i],rank=1+sum(abs(h)>abs(h[i])),n=sum(np.isfinite(h)),strict=int(c[i]),loose=int(p[i]),signs=''.join('+'if v>0 else '-'if v<0 else'0'for v in Z[i]))
   out.append(row)
 save('stress',out)
if __name__=='__main__':run()
