#include "step.c"
void high(const Grid *a,const Grid *b,const Grid *w,int model,int n,double *z,double start,int steps,double h){
 double dt=86400*h;
 for(int i=0;i<steps;i++){
  double day=start+i*h;
  double base[]={0,.5,.5,1}, weight[]={1,2,2,1};
  Slice g[4],v[4],r[4];
  for(int j=0;j<4;j++){
   double t=day+h*base[j];g[j]=frame(a,t);v[j]=frame(b,t);r[j]=frame(w,t);
  }
  for(int k=0;k<n;k++){
   double *p=z+4*k;
   if(p[3])continue;
   double x=p[0],y=p[1],sx=0,sy=0,dx=0,dy=0;
   for(int j=0;j<4;j++){
    int rc=flow(a,b,w,r[j],model==2,0,g[j],v[j],x+dx*dt*base[j],y+dy*dt*base[j],model==1?.012:0,0,0,0,0,&dx,&dy);
    if(rc){p[3]=rc;break;}
    sx+=weight[j]*dx; sy+=weight[j]*dy;
   }
   if(!p[3]){
    p[0]+=dt*sx/6;p[1]+=dt*sy/6;p[2]+=h;
   }
  }
 }
 for(int k=0;k<n;k++){
  double *p=z+4*k,u,v;
  if(!p[3])p[3]=flow(a,b,w,frame(w,start+steps*h),model==2,0,frame(a,start+steps*h),frame(b,start+steps*h),p[0],p[1],model==1?.012:0,0,0,0,0,&u,&v);
 }
}
