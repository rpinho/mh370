#include <math.h>
#include <stddef.h>
#include <stdint.h>
// Regional subset. Fail closed unless all indexed corners are finite.
typedef struct {
 const float *z;
 const double *dates;
 int nx,ny,nt;
 double x0,y0,dx,dy;
} series;
typedef struct {
 const float *z;
 size_t skip;
 int nx,ny;
 double x0,y0,dx,dy,wt;
} interp;
static interp frame(series *s,double t){
 int k=0;
 while(k<s->nt-2 && s->dates[k+1] < t) k++;
 size_t skip=(size_t)2*s->nx*s->ny;
 interp g={s->z+k*skip,skip,s->nx,s->ny,s->x0,s->y0,s->dx,s->dy,(t-s->dates[k])/(s->dates[k+1]-s->dates[k])};
 return g;
}
static inline double blend(double x,double y,double t){
 return x+(y-x)*t;
}
static inline double eval(interp s,double x,double y,int c) {
 double a=(x-s.x0)/s.dx,b=(y-s.y0)/s.dy;
 if(!(s.wt>=0 && s.wt<=1 && a>=0 && b>=0 && a<s.nx-1 && b<s.ny-1)) return NAN;
 int i=(int)a,j=(int)b;
 const float *f=s.z+2*(s.nx*j+i)+c;
 const float *g=f+s.skip;
 double l=blend(blend(f[0],g[0],s.wt),blend(f[2],g[2],s.wt),a-i);
 g+=s.nx*2;f+=s.nx*2;
 double h=blend(blend(f[0],g[0],s.wt),blend(f[2],g[2],s.wt),a-i);
 return blend(l,h,b-j);
}
int advance(series *a, series *v, series *w, int points, double *row,int n, double turn,int shape){
 const double step=30.*86400/n, rad=acos(-1.)/180,co=.10*cos(turn*rad),si=.10*sin(turn*rad);
 int stages=(shape==0?2:4);
 const double weight[]={1./6,1./3,1./3,1./6};
 for(int it=0;it<n;it++){
   interp u[4],s[4],b[4];
   for(int stage=0;stage<stages;stage++){
     double t=1./72+30.*(it+(stage==0?0:(stage==3?1:.5)))/n;
     u[stage]=frame(a,t); s[stage]=frame(v,t);b[stage]=frame(w,t);
   }
   for(int i=0;i<2*points;i+=2){
     double lon=row[i],lat=row[i+1],x=lon,y=lat,sx=0,sy=0;
     for(int stage=0;stage<stages;stage++){
       double windx=eval(b[stage],x,y,0), windy=eval(b[stage],x,y,1);
       double speed=sqrt(windx*windx+windy*windy);
       double ue=eval(u[stage],x,y,0)+eval(s[stage],x,y,0)+(speed>0?(co*windx-si*windy)/speed:0);
       double un=eval(u[stage],x,y,1)+eval(s[stage],x,y,1)+(speed>0?(si*windx+co*windy)/speed:0);
       if(!isfinite(ue+un+speed))return 1;
       double dx=step*ue/(111195.0802335329*cos(y*rad)),dy=step*un/111195.0802335329;
       if(shape==2){
        double e2=.0066943799901413165, q=sin(y*rad),h=1-e2*q*q;
        dx=step*ue*sqrt(h)/(6378137*rad*cos(y*rad));
        dy=step*un*pow(h,1.5)/(6378137*rad*(1-e2));
       }
       x=lon+dx*(stage==2?1:.5); y=lat+dy*(stage==2?1:.5);
       double wt=stages==2?(stage==1):weight[stage];
       sx+=wt*dx;sy+=wt*dy;
     }
     row[i]=lon+sx;row[i+1]=lat+sy;
   }
 }
 return 0;
}
