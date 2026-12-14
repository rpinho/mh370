// Native rectangle aggregation. Bits 1,2 indicate any and complete support.
// Bits 4,8 are the corresponding flags under the alternative zero rule.
#include <stdint.h>
#include <algorithm>
template<typename T> void reduce_impl(const T* src, int h, int w,
 const int* ys,const int* xs,int nr,int nc,int dhj,uint8_t* out){
 for(int j=0;j<nr;++j){
  int a=ys[2*j], b=ys[2*j+1];
  for(int i=0;i<nc;++i){
   int c=xs[2*i], d=xs[2*i+1];
   bool full=(a>=0 && b<=h && c>=0 && d<=w);
   bool some=false,alt=false,all=full,allalt=full;
   for(int y=std::max(0,a);y<std::min(h,b);++y){
    const T* row=src+size_t(y)*w;
    for(int x=std::max(0,c);x<std::min(w,d);++x){
     T z=row[x];
     bool base= z!=0 && !(dhj && z==256);
     bool other=dhj ? (z!=256):base;
     some |= base; all &= base; alt |= other; allalt &= other;
    }
   }
   out[size_t(j)*nc+i]=some+2*all+4*alt+8*allalt;
  }
 }
}
extern "C" void reduce(const void* src,int bytes,int h,int w,
 const int* ys,const int* xs,int nr,int nc,int dhj,uint8_t* out){
 if(bytes==1)reduce_impl((const uint8_t*)src,h,w,ys,xs,nr,nc,dhj,out);
 else reduce_impl((const uint16_t*)src,h,w,ys,xs,nr,nc,dhj,out);
}
extern "C" void histogram(const void* src,int bytes,size_t n,uint64_t* bins) {
 if(bytes==1){auto p=(const uint8_t*)src;for(size_t j=0;j<n;j++)++bins[p[j]];}
 else {auto p=(const uint16_t*)src;for(size_t j=0;j<n;j++)++bins[p[j]];}
}
