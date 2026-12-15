#include <cmath>
#include <algorithm>
constexpr double rad=0.017453292519943295,f=1/298.257223563,e=f*(2-f);
struct W{
 const double *w,*cfg;
 bool get(double x,double y,double t,double h,double&u,double&v)const{
 if(cfg[0]==0){u=v=0;return true;}
 int nx=cfg[0],ny=cfg[1],nz=cfg[2];
 double a=(x-cfg[3])/cfg[5],b=(y-cfg[4])/cfg[5],r=(1169.416+t)/cfg[6];
 int i=floor(a),j=floor(b);
 if(i<0||i>=nx-1||j<0||j>=ny-1||r<0||r>1)return false;
 a-=i;b-=j;
 auto val=[&](int l,int k){
  const double* q=w+((j*nx+i)*nz+l)*3+k;
  auto layer=[&](int o){
   auto row=[&](int s){return q[s]+a*(q[s+3*nz]-q[s]);};
   return row(o)+b*(row(o+3*nz*nx)-row(o));
  };
  return layer(0)+r*(layer(3*nz*nx*ny)-layer(0));};
 int l=0;double low=val(0,0),high=val(1,0);
 while(high<h && l<nz-2){l++;low=high;high=val(l+1,0);}
 if(high<h||high<=low)return false;
 double p=std::max(0.,(h-low)/(high-low));
 u=val(l,1)*(1-p)+val(l+1,1)*p;v=val(l,2)*(1-p)+val(l+1,2)*p;return true;
 }
};
extern "C" int lookup(double*w,double*cfg,double*data,int n,double*out){
 W field{w,cfg};for(int i=0;i<n;i++,data+=4,out+=2)if(!field.get(data[0],data[1],data[2],data[3],out[0],out[1]))return -1;return 0;
}
extern "C" int fly(double*w,double*cfg,double*path,int n,double*heads,int m,double x,double y,int*ids,double*out,int passes){
 W field{w,cfg};
 for(int j=0;j<m;j++){
  double lon=x,lat=y,c=cos(heads[j]*rad),s=sin(heads[j]*rad);
  int k=2;
  for(int i=n-1;i>=0;i--){
   double* p=path+4*i;
   if(k>=0&&ids[k]==i){
    double* o=out+12*j+4*k;o[0]=lon;o[1]=lat;if(!field.get(lon,lat,p[0],p[1],o[2],o[3]))return -1;
    k--;
   }
   if(!i)break;
   double dt=p[-4]-p[0],h=.5*(p[1]+p[-3]),t=.5*(p[0]+p[-4]);
   if(dt>=0)return -2;
   double de=p[-2]-p[2],dn=p[-1]-p[3],dx=0,dy=0;
   for(int l=0;l<passes;l++){
    double u,v;
    if(!field.get(lon+.5*dx,lat+.5*dy,t,h,u,v))return -3;
    double q=(lat+.5*dy)*rad,r=1-e*sin(q)*sin(q),rn=6378137/sqrt(r),rm=rn*(1-e)/r;
    dx=(c*de+s*dn+dt*u)/((rn+h)*cos(q)*rad);dy=(c*dn-s*de+dt*v)/((rm+h)*rad);
   }
   lon+=dx;lat+=dy;
  }
  if(k!=-1)return -4;
 }
 return 0;
}
