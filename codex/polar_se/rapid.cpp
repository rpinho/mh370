#include <cmath>
#include <algorithm>
using namespace std;
constexpr double D=M_PI/180.,G=9.80665,E2=.0066943799901413165;
struct State {
 double h,x,y,e,n;
 State operator+(const State& a)const{return {h+a.h,x+a.x,y+a.y,e+a.e,n+a.n};}
 State operator*(double k)const{return {h*k,x*k,y*k,e*k,n*k};}
};
struct Atmos {double p,T,u,v;};
extern "C" void trial(double *coeff,double *lp,double *initial,double *t,double *angle,double *out,int count,int first,int second,double mix){
 auto atm=[&](double tau,double x,double y,double h)->Atmos{
  double i=(x-85.)/2.5,j=(15.-y)/2.5;
  int ix=clamp((int)i,0,5),iy=clamp((int)j,0,21);
  x=i-ix;y=j-iy;
  double r=(1169.416+tau)/21600.;
  auto val=[&](double*p){return p[0]+p[1]*x+y*(p[2]+x*p[3])+r*(p[4]+p[5]*x+y*(p[6]+x*p[7]));};
  double *p=coeff+8*4*11*(iy*6+ix);
  int k=0;while (k<9 && h>val(p+32)){k++;p+=32;}
  double h0=val(p),w=max(0.,(h-h0)/(val(p+32)-h0));
  auto get=[&](int z){return val(p+8*z)*(1-w)+w*val(p+8*z+32);};
  return {exp(lp[k]+w*(lp[k+1]-lp[k])),get(1),get(2),get(3)};
 };
 double loadmin=9,loadmax=0,clmax=0,casmax=0,machmax=0,minalt=1e5;int index=0;
 auto ode=[&](double tau, State Y,int k)->State{
   auto [h,x,y,E,N]=Y;
   double *a=angle+3*k;
   double s=sin(a[0]),c=cos(a[0]),sb=sin(a[2]),cb=cos(a[2]);
   auto [p,T,u,v]=atm(tau,x,y,h);
   double e=E-u,n=N-v,vh=sqrt(e*e+n*n),V=vh/c;
   e/=vh;n/=vh;
   double dz=-V*s,r=1-E2*pow(sin(y*D),2),rn=6378137./sqrt(r);
   double dx=E/(D*cos(y*D)*(rn+h)),dy=N/(D*(rn*(1.-E2)/r+h));
   double dt=.0002;
   auto w=atm(tau+dt,x+dx*dt,y+dy*dt,h+dz*dt);
   double head=((w.u-u)*e+(w.v-v)*n)/dt;
   double L=(G*c-V*a[1]+head*s)/cb,q=.5*V*V*p*427.8/(T*287.05287*174369.);
   double cl=L/q,drag=q*((.034-.01*mix)+(.051-.004*mix)*cl*cl);
   double f=L*cb*s-drag*c,rgt=L*sb;
   double ma2=V*V/(1.4*287.05287*T),qc=(pow(1+.2*ma2,3.5)-1.)*p/101325.;
   double cas=340.294*sqrt(5*(pow(1+qc,2./7)-1))*3600./1852;
   loadmin=min(loadmin,L/G);loadmax=max(loadmax,L/G);casmax=max(casmax,cas);machmax=max(machmax,sqrt(ma2));clmax=max(clmax,cl);
   return {dz,dx,dy,f*e+rgt*n,f*n-rgt*e};
 };
 State z={initial[0],initial[1],initial[2],initial[3],initial[4]};
 auto save=[&](int j){out[j]=z.h;out[j+1]=z.x;out[j+2]=z.y;out[j+3]=z.e;out[j+4]=z.n;};
 for(int i=0;i<count-1;i++){
    if(i==first)save(10);
    if(i==second)save(15);
    double step=t[i+1]-t[i],mid=t[i]+.5*step;
    auto a=ode(t[i],z,2*i),b=ode(mid,z+a*(step/2),2*i+1),c=ode(mid,z+b*(step/2),2*i+1),d=ode(t[i+1],z+c*step,2*i+2);
    if(abs(t[i]-(t[count-1]-10.))<1e-6)out[20]=z.h;
    z=z+(a+(b+c)*2+d)*(step/6);
 }
 save(0);out[5]=loadmin;out[6]=loadmax;out[7]=clmax;out[8]=casmax;out[9]=machmax;
}
