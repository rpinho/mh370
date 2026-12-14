#include <stdint.h>
#include <algorithm>
using namespace std;
template<class T> void scan(const T *p,int pitch,int h,int w,int val,
   const int *ys,const int *xs,int ny,int nx,int y0,int x0,uint8_t *f,int stride){
    for(int i=0;i<ny;++i){
        int a=max(ys[i],y0)-y0, b=min(ys[i+ny],y0+h)-y0;
        for(int j=0;j<nx;++j){
            int c=max(xs[j],x0)-x0,d=min(xs[j+nx],x0+w)-x0;
            if(a>=b||c>=d)continue;
            int flag=0;
            if(val>=0)flag=(val==256?2:val==0?4:1);
            else {
              for(int y=a;y<b;++y){
                auto row=p+y*pitch;
                for(int x=c;x<d;++x){
                  auto z=row[x];
                  flag|=(z==256?2:z==0?4:1);
                }
              }
            }
            f[i*stride+j]|=uint8_t(flag);
        }
    }
}
extern "C" void mark(const void *p,int bytes,int pitch,int h,int w,int val,
    const int *ys,const int *xs,int ny,int nx,int y0,int x0,uint8_t *f,int stride){
    if(bytes==1)scan((const uint8_t*)p,pitch,h,w,val,ys,xs,ny,nx,y0,x0,f,stride);
    else scan((const uint16_t*)p,pitch,h,w,val,ys,xs,ny,nx,y0,x0,f,stride);
}
