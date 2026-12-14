from pathlib import Path
s=Path('step.c').read_text()
s=s.replace('void drift(const Grid *a,','void switchflow(const Grid *first,const Grid *after,double cutoff,')
s=s.replace('int stride=4+3*nr;', 'int stride=5+3*nr;')
s=s.replace('double d=begin+h*m;', 'const Grid *a=(m*h<cutoff)?first:after; double d=begin+h*m;')
s=s.replace('r[0]=x;r[1]=y;', '''if(r[1]<-25 && y>=-25) {
    double f=(-25-r[1])/(y-r[1]);
    double lon=r[0]+(x-r[0])*f;
    if(lon<70 && fabs(lon-55.5)*MDEG*cos(25*DEG)<=500000 && r[stride-1]<0)
     r[stride-1]=(m+f)*h;
   }
   r[0]=x;r[1]=y;''')
Path('switch.c').write_text(s)
