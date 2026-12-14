#include <array>
#include <algorithm>
#include <vector>
#include <limits>
#include <cmath>
using V=std::array<double,3>;
struct Segment {V start,vec;double inv;};
struct Node{V low,high;int l,r,a,b;};
struct Index{
 std::vector<Node> m;
 std::vector<Segment> s;
 int build(int a,int b){
  Node n{};n.a=a;n.b=b;n.l=-1;n.r=-1;
  for(int i=0;i<3;i++){
   n.low[i]=1e9;n.high[i]=-1e9;
   for(int j=a;j<b;j++){
    const auto &u=s[j];double x=u.start[i],y=x+u.vec[i];n.low[i]=std::min({n.low[i],x,y});n.high[i]=std::max({n.high[i],x,y});
   }
  }
  if(b-a>10){
   int d=0;for(int i=1;i<3;i++)if(n.high[i]-n.low[i]>n.high[d]-n.low[d])d=i;
   int c=(a+b)/2;
   std::nth_element(s.begin()+a,s.begin()+c,s.begin()+b,[d](const Segment &x,const Segment &y){return x.start[d]*2+x.vec[d]<y.start[d]*2+y.vec[d];});
   n.l=build(a,c);n.r=build(c,b);
  }
  m.push_back(n);return m.size()-1;
 }
 inline double bound(const V &x,int i)const{
  auto &n=m[i];double sum=0;
  for(int k=0;k<3;k++){double t=std::max({n.low[k]-x[k],x[k]-n.high[k],0.});sum+=t*t;}return sum;
 }
 void query(const V &x,int i,double &d,V *hit)const{
  auto &n=m[i];
  if(n.l!=-1){
   int l=n.l,r=n.r;double l0=bound(x,l),r0=bound(x,r);
   if(r0<l0){std::swap(l0,r0);std::swap(l,r);}
   if(l0<d)query(x,l,d,hit);
   if(r0<d)query(x,r,d,hit);
   return;
  }
  for(int j=n.a;j<n.b;j++){
   const auto &s0=s[j];V u;double t=0;
   for(int k=0;k<3;k++){u[k]=x[k]-s0.start[k];t+=u[k]*s0.vec[k];}
   t=std::clamp(t*s0.inv,0.,1.);
   double e=0;
   for(int k=0;k<3;k++){double v=u[k]-t*s0.vec[k];e+=v*v;}
   if(e<d){d=e;if(hit)for(int k=0;k<3;k++)(*hit)[k]=s0.start[k]+t*s0.vec[k];}
  }
 }
};
extern "C" void* create(double *v,int count){
 auto q=new Index;
 for(int j=0;j<count;j++){
  Segment s{};double d=0;
  for(int i=0;i<3;i++){s.start[i]=v[6*j+i];s.vec[i]=v[6*j+3+i]-s.start[i];d+=s.vec[i]*s.vec[i];}
  if(d>0){s.inv=1./d;q->s.push_back(s);}
 }
 q->build(0,q->s.size());return q;
}
extern "C" void dist(Index *q,const V *x,int count,double cap,double *out,V *hit){
 for(int i=0;i<count;i++){
  double d=cap*cap;q->query(x[i],q->m.size()-1,d,hit?hit+i:nullptr);out[i]=sqrt(d);
 }
}
