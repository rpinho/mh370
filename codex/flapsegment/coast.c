#include "coast_hit.h"
#include <stdlib.h>
static Shore *active_coast=NULL;
int coast_init(const char *file){
 Shore *s=(Shore *)malloc(sizeof(Shore));
 if(!s)return -1;
 if(!shore_load(file,s)){free(s);return -2;}
 free(active_coast);active_coast=s;return 0;
}
void coast_close(void){free(active_coast);active_coast=NULL;}
static inline int slab(double a,double d,double low,double high,double *begin,double *end){
 if(d==0.)return a>=low && a<=high;
 double p=(low-a)/d,q=(high-a)/d;
 if(p>q){double t=q;q=p;p=t;}
 if(p>*begin)*begin=p;
 if(q<*end)*end=q;
 return *begin<=*end;
}
static inline double cross2(double x,double y,double u,double v){return x*v-y*u;}
static inline double intersectone(const double *a,double x,double y,double dx,double dy,double lo,double hi){
 double u=a[2]-a[0],v=a[3]-a[1],r=a[0]-x,s=a[1]-y;
 double den=cross2(dx,dy,u,v),D=fabs(dx)+fabs(dy),L=fabs(u)+fabs(v);
 const double tol=5.e-13; /* coordinate tolerance in degrees */
 if(D==0.){
  if(L==0.)return fabs(r)+fabs(s)<=tol?0.:INFINITY;
  if(fabs(cross2(r,s,u,v))>tol*L)return INFINITY;
  double q=-(r*u+s*v),length=u*u+v*v;
  return q>=-tol*L && q<=length+tol*L?0.:INFINITY;
 }
 /* Handle rounded points interpolated on a source edge before dividing
  * by a tiny determinant. Two endpoints independently within tol of the
  * original edge imply a collinear overlap at input precision. */
 double cr=cross2(r,s,u,v);
 int starts=L>0. && fabs(cr)<=tol*L && -(r*u+s*v)>=-tol*L && -(r*u+s*v)<=u*u+v*v+tol*L;
 if(starts && lo==0.)return 0.;
 int ends=L>0. && fabs(cr-den)<=tol*L && (dx-r)*u+(dy-s)*v>=-tol*L && (dx-r)*u+(dy-s)*v<=u*u+v*v+tol*L;
 int aligned=L>0. && fabs(cr)<=tol*L && fabs(cr-den)<=tol*L;
 if(aligned || fabs(den)<=8.*DBL_EPSILON*D*L){
  if(!aligned && fabs(cross2(r,s,dx,dy))>tol*D)return INFINITY;
  double p,q;
  if(fabs(dx)>=fabs(dy)){p=r/dx;q=(r+u)/dx;}
  else{p=s/dy;q=(s+v)/dy;}
  if(p>q){double w=q;q=p;p=w;}
  if(q<lo-tol/D || p>hi+tol/D)return INFINITY;
  return p<lo?lo:(p>hi?hi:p);
 }
 if(ends && hi==1.)return 1.;
 double t=cr/den;
 if(t<lo-tol/D || t>hi+tol/D)return INFINITY;
 double h=cross2(r,s,dx,dy)/den;
 if(h< -tol/L || h>1.+tol/L)return INFINITY;
 return t<lo?lo:(t>hi?hi:t);
}
double coast_hit_on(const Shore *s,double x,double y,double xx,double yy){
 double dx=xx-x,dy=yy-y;
 if(!s||!isfinite(x)||!isfinite(y)||!isfinite(dx)||!isfinite(dy))return NAN;
 if((x<17.&&xx<17.)||(x>66.&&xx>66.)||(y< -37.&&yy< -37.)||(y> -2.&&yy> -2.))return INFINITY;
 double lo=0.,hi=1.;
 if((x<17.||x>66.||xx<17.||xx>66.) && !slab(x,dx,17.,66.,&lo,&hi))return INFINITY;
 if((y< -37.||y> -2.||yy< -37.||yy> -2.) && !slab(y,dy,-37.,-2.,&lo,&hi))return INFINITY;
 /* Each midpoint bin has 0.05 degree padding in both axes. With max
  * per-axis length <0.098 each subsegment fits entirely inside its bin
  * plus padding. Check candidate edges against the original whole step. */
 double span=hi-lo,extent=fmax(fabs(dx),fabs(dy))*span;
 if(!(extent<=50.))return NAN;
 int count=1+(int)(extent*10.25),prev=-1;
 double step=span/count,first=INFINITY;
 for(int i=0;i<count;i++){
  double t=lo+(i+.5)*step;
  int j=(int)((x+dx*t-17.)*10.),k=(int)((y+dy*t+37.)*10.);
  if(j<0)j=0;
  if(j>489)j=489;
  if(k<0)k=0;
  if(k>349)k=349;
  int bin=k*490+j;
  if(bin!=prev){
   for(uint32_t b=s->off[bin];b<s->off[bin+1];b++){
    const double *a=s->seg[s->idx[b]];
    if((a[0]<x&&a[0]<xx&&a[2]<x&&a[2]<xx)||(a[0]>x&&a[0]>xx&&a[2]>x&&a[2]>xx)||
       (a[1]<y&&a[1]<yy&&a[3]<y&&a[3]<yy)||(a[1]>y&&a[1]>yy&&a[3]>y&&a[3]>yy))continue;
    double f=intersectone(a,x,y,dx,dy,lo,hi);
    if(f<first)first=f;
   }
   prev=bin;
  }
  if(first<=lo+(i+1)*step)return first;
 }
 return first;
}
double coast_hit(double x,double y,double xx,double yy){return coast_hit_on(active_coast,x,y,xx,yy);}
void coast_hits(size_t n,const double *x0,const double *y0,const double *x1,const double *y1,double *out){
 for(size_t i=0;i<n;i++)out[i]=coast_hit(x0[i],y0[i],x1[i],y1[i]);
}
