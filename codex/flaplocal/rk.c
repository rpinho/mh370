#include <math.h>
typedef struct {int nt,ny,nx;double *t,*y,*x,*v;} Field;
static int idx(double *x,int n,double z,double *w){
 if (!isfinite(z)||z<x[0]||z>x[n-1])return -1;
 int l=0,u=n-1;
 while (u>l+1){int m=(l+u)/2;if(z<x[m])u=m;else l=m;}
 *w=(z-x[l])/(x[u]-x[l]);return l;
}
static int sample(Field *g,double t,double x,double y,double *d,double factor){
 double a,b,c;
 int i=idx(g->t,g->nt,t,&a),j=idx(g->y,g->ny,y,&b),k=idx(g->x,g->nx,x,&c);
 if(i<0||j<0||k<0)return 0;
 for(int q=0;q<2;q++)for(int r=0;r<2;r++)for(int s=0;s<2;s++){
  double w=factor*(q?a:1-a)*(r?b:1-b)*(s?c:1-c);
  int o=2*(((i+q)*g->ny+j+r)*g->nx+k+s);
  d[0]+=w*g->v[o];d[1]+=w*g->v[o+1];
 }
 return 1;
}
static int rate(Field *o,Field *w,double f,double t,double x,double y,double *d){
 d[0]=d[1]=0;
 if(!sample(o,t,x,y,d,1)||!sample(w,t,x,y,d,f))return 0;
 const double rad=M_PI/180, e=.0066943799901413165;
 double phi=y*rad,k=1-e*sin(phi)*sin(phi),fac=3600*sqrt(k)/(6378137*rad);
 d[0]*=fac/cos(phi);d[1]*=fac*k/(1-e);return 1;
}
double solve(Field *o,Field *w,double f,int n,double *p){
 double h=360./n;
 for(int j=0;j<n;j++){
  double a[2],b[2],c[2],d[2],t=j*h,x=p[0],y=p[1];
  if(!rate(o,w,f,t,x,y,a)||!rate(o,w,f,t+h/2,x+h*a[0]/2,y+h*a[1]/2,b)
     ||!rate(o,w,f,t+h/2,x+h*b[0]/2,y+h*b[1]/2,c)||!rate(o,w,f,t+h,x+h*c[0],y+h*c[1],d))return t;
  for(int k=0;k<2;k++)p[k]+=h*(a[k]+2*b[k]+2*c[k]+d[k])/6;
 }
 double d[2];
 return rate(o,w,f,360,p[0],p[1],d)?-1:360;
}
