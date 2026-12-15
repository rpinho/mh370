#include <cmath>
#include <algorithm>
using namespace std;
constexpr double D=M_PI/180.,G=9.80665;
struct Y {
 double h,v,b,x,y;
 Y add(const Y &a, double w)const{return {h+w*a.h,v+w*a.v,b+w*a.b,x+w*a.x,y+w*a.y};}
};
extern "C" void trial(double *z, double *time, int n, double initial, double second, int steps, double *out){
 double rec=time[0]-9.027,hold=z[n],loadMax=0,clMax=0,casMax=0;
 double minN=1;
 auto fun=[&](double t, Y a)->Y{
  double da=(second-initial)/8.027,ga;
  if(t<=8.027) ga=initial+t*da;
  else if(t<9.027){double f=t-8.027;ga=second+da*f*(1-.5*f);da*=1-f;}
  else{
   int i=0;while(i<n-1 && t>time[i])i++;
   double start=i==0?9.027:time[i-1],len=time[i]-start,v0=i==0?second+.5*da:z[i-1]*D,dk=z[i]*D-v0;
   double f=clamp((t-start)/len,0.,1.);
   ga=v0+dk*f*f*(3-2*f);da=6*f*(1-f)*dk/len;
  }
  double w=t-time[0],r=clamp(min(w,hold+24-w)/12.,0.,1.);
  double roll=15*D*(1-cos(r*M_PI)),s=sin(ga),c=cos(ga);
  double N=(c-a.v*da/G)/cos(roll),temp=288.15-.0065*a.h;
  double p=101325*pow(temp/288.15,G/.0065/287.05287),dyn=p*a.v*a.v*427.8/(287.05287*temp*2*174369*G);
  double cl=N/dyn,drag=dyn*(.034+.051*cl*cl);
  loadMax=max(N,loadMax);minN=min(N,minN);clMax=max(cl,clMax);
  double mach2=a.v*a.v/(1.4*287.05287*temp);
  double cas=340.294*sqrt(5*(pow(1+p/101325*(pow(1+.2*mach2,3.5)-1),2./7)-1))*3600/1852;
  casMax=max(casMax,cas);
  double b=a.b,lat=a.y;
  double W=1-.0066943799901413165*pow(sin(lat),2),rn=6378137/sqrt(W),rm=rn*(1-.0066943799901413165)/W;
  return {-a.v*s,G*(s-drag),G*N*sin(roll)/(a.v*c),a.v*c*sin(b)/((rn+a.h)*cos(lat)),a.v*c*cos(b)/(rm+a.h)};
 };
 Y y={10000,185.2,M_PI,out[0],out[1]};
 for(int i=0;i<steps;i++){
  double dt=501./steps,t=i*dt;
  Y k=fun(t,y),l=fun(t+dt/2,y.add(k,dt/2)),m=fun(t+dt/2,y.add(l,dt/2)),o=fun(t+dt,y.add(m,dt));
  y=y.add(k,dt/6).add(l,dt/3).add(m,dt/3).add(o,dt/6);
 }
 double p[]={y.x/D,y.y/D,y.h,loadMax,minN,clMax,casMax,y.v};
 copy(p,p+8,out);
}
