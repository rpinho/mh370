#include <math.h>
typedef struct{int nx,ny; double x0,y0,hx,hy; const double *d;} Grid;
int lookup(const Grid *f,int t,double y,double x,double *u,double *v){
 *u=*v=0;
 double a=(x-f->x0)/f->hx,b=(y-f->y0)/f->hy;
 if(!(a>=0 && b>=0 && a<=f->nx-1.0001 && b<=f->ny-1.0001))return 0;
 int i=(int)a,j=(int)b; a-=i;b-=j;
 const double *q=f->d+2*(i+f->nx*(j+f->ny*t));
 double w=0,p=0,s=0;
 for(int r=0;r<2;r++) for(int k=0;k<2;k++){
   int z=2*(r*f->nx+k);double wt=(r?b:1-b)*(k?a:1-a);
   if(isfinite(q[z])){w+=wt;p+=q[z]*wt;s+=q[z+1]*wt;}
 }
 if(w<=1e-6)return 0;
 *u=p/w;*v=s/w;return 1;
}
static inline void flow(Grid *g,int t,Grid *wnd,int m,double y,double x,double e,double f,double *u,double *v){
 double a,b;lookup(g,t,y,x,u,v);lookup(wnd,m,y,x,&a,&b);
 *u+=e*a-f*b;*v+=e*b+f*a;
}
void integrate(Grid *g,int soda,int steps,int n,double *state,const double *draws,const double *box,double beach){
 const double ds=86400.*180./(M_PI*6371000.);
 for(int d=0;d<steps;d++){
  int m=(int)((d+7)/30.4375),clim=(2+m)%12,use=soda && m<22;
  int wind=m<34?m:33, t=use?m:clim;
  for(int i=0;i<n;i++){
   double *s=state+8*i;
   if(s[4]!=-1)continue;
   const double *p=draws+3*(n*d+i);
   double y=s[0],x=s[1],cy=fmax(.15,cos(y*M_PI/180.)),u,v,a,b,h,j;
   flow(g+use,t,g+2,wind,y,x,s[2],s[3],&u,&v);
   flow(g+use,t,g+2,wind,y+v*ds,x+u*ds/cy,s[2],s[3],&a,&b);
   lookup(g+3,0,y,x,&h,&j);
   double sigma=sqrt(2*h*86400)*ds/86400.;
   double yy=y+.5*(v+b)*ds+sigma*p[0],xx=x+(.5*(u+a)*ds+sigma*p[1])/cy;
   int wet=lookup(g,clim,yy,xx,&h,&j);
   int exit=(yy< -51.5 || yy>9.5 || xx<10.5 || xx>124.5);
   if(!wet || p[2]<beach)for(int r=0;r<7;r++){
    const double *bb=box+r*4;
    if(yy>=bb[0] && yy<=bb[1] && xx>=bb[2] && xx<=bb[3]){
      s[4]=r;break;
    }
   }
   if(exit && s[4]==-1)s[4]=7;
   if(s[4]!=-1||wet){s[0]=yy;s[1]=xx;}else s[6]++;
   if(d>=54 && d<85 && !lookup(g+2,wind,y,x,&h,&j))s[7]++;
   s[5]=d;
  }
 }
}
