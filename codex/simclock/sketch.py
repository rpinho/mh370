import zipfile,numpy as np
from PIL import Image,ImageDraw
z=zipfile.ZipFile('boeing.zip')
out=Image.new('RGB',(1550,1050),'white');dr=ImageDraw.Draw(out)
for i,n in enumerate(z.namelist()):
 t,x,y,h=np.loadtxt(z.open(n),delimiter=',',skiprows=1).T
 a=x[-1];b=y[-1]
 x=x-a;y=b-y
 selected=y>-48
 left=i%5*310+10;top=i//5*525+10
 xx=(x-x[selected].min())*6+left
 yy=(y-y[selected].min())*6+top
 dr.line(list(zip(xx[selected],yy[selected])),fill='black',width=2)
 for j in range(len(t)-1,-1,-120):
  if not selected[j]:continue
  u=xx[j];v=yy[j]
  dr.ellipse([u-4,v-4,u+4,v+4],fill='red'if j==len(t)-1 else 'blue')
  dr.text((u+5,v),str(j),fill='green')
 dr.text((left,top-7),str(i+1),fill='black')
out.save('../raw/shapes.png')
