#include <math.h>
#include <stdint.h>
#include <stddef.h>
#define DEG 0.017453292519943295
#define MDEG 111195.0802335329
typedef struct { int nx,ny,nt; double x0,y0,dx,dy; const double *t; const float *uv; } Grid;
typedef struct { const float *a,*b; double f; } Slice;

static Slice frame(const Grid *g,double day) {
    int i=0,j=g->nt-1;
    while(j-i>1){int m=(i+j)/2;if(g->t[m]>day)j=m;else i=m;}
    int stride=g->nx*g->ny*2;
    Slice z={g->uv+i*stride,g->uv+j*stride,(day-g->t[i])/(g->t[j]-g->t[i])};
    return z;
}
static int sample(const Grid *g,Slice s,double x,double y,double *u,double *v) {
    double a=(x-g->x0)/g->dx,b=(y-g->y0)/g->dy;
    if(a<0||b<0||a>=g->nx-1||b>=g->ny-1||s.f<0||s.f>1)return 1;
    int i=(int)a,j=(int)b; a-=i;b-=j;
    int l=2*(i+j*g->nx);
    if(isnan(s.a[l+2*((a>=.5)+g->nx*(b>=.5))]))return 2;
    double tot=0,p=0,q=0;
    for(int r=0;r<2;r++)for(int c=0;c<2;c++){
        int m=l+2*(c+g->nx*r);
        if(isnan(s.a[m]))continue;
        double w=(r?b:1-b)*(c?a:1-a);
        p+=w*((1-s.f)*s.a[m]+s.f*s.b[m]);
        q+=w*((1-s.f)*s.a[m+1]+s.f*s.b[m+1]);tot+=w;
    }
    *u=p/tot;*v=q/tot;return 0;
}
int query(const Grid *g,double day,double x,double y,double *val){
    return sample(g,frame(g,day),x,y,val,val+1);
}
static int flow(const Grid *a,const Grid *w,const Grid *wave,Slice r,double wc,double ws,Slice p,Slice q,double x,double y,double c,double s,double ec,double es,double low,double *dx,double *dy){
    double u,v,f,g;int err=sample(a,p,x,y,&u,&v);
    if(err)return err;
    if(sample(w,q,x,y,&f,&g))return 1;
    if(wc||ws){
        double wx,wy;
        if(sample(wave,r,x,y,&wx,&wy))return 1;
        u+=wc*wx-ws*wy;v+=wc*wy+ws*wx;
    }
    double mag=hypot(f,g);
    if(low<0 && mag < -low){ec*=mag/(-low);es*=mag/(-low);}
    if(mag>0 && mag>=low) { c+=ec/mag; s+=es/mag; }
    *dx=(u+c*f-s*g)/(MDEG*cos(DEG*y));*dy=(v+s*f+c*g)/MDEG;
    return 0;
}
static double uniform(uint64_t *r) {
    uint64_t t=(*r+=UINT64_C(0x9e3779b97f4a7c15));
    t=(t^(t>>30))*UINT64_C(0xbf58476d1ce4e5b9);
    t=(t^(t>>27))*UINT64_C(0x94d049bb133111eb);
    return ((double)((t^(t>>31))>>12)+.5)*0x1.0p-52;
}
// rows contain x,y,elapsed,stop code, then minimum distance in three windows per region
void switchflow(const Grid *first,const Grid *after,double cutoff,const Grid *w,const Grid *wave,double weight,double rot,int n,double *out,uint64_t seed,double begin,int steps,double h,double k,double frac,double theta,double extra,double turn,double low,int mid,int nr,const double *regions){
    int stride=5+3*nr;
    double dt=h*86400,sd=sqrt(2*k*dt),c=frac*cos(theta*DEG),s=frac*sin(theta*DEG);
    double wc=weight*cos(rot*DEG),ws=weight*sin(rot*DEG);
    double ec=extra*cos(turn*DEG),es=extra*sin(turn*DEG);
    for(int m=0;m<=steps;m++){
        const Grid *a=(m*h<cutoff)?first:after; double d=begin+h*m;
        Slice p=frame(a,d),q=frame(w,d),p2=frame(a,d+h*.5),q2=frame(w,d+h*.5);
        Slice h1=frame(wave,d),h2=frame(wave,d+h*.5);
        for(int i=0;i<n;i++){
            double *r=out+stride*i,dx,dy,x=r[0],y=r[1];
            if(r[3]!=0)continue;
            r[2]=m*h;
            int err=flow(a,w,wave,h1,wc,ws,p,q,x,y,c,s,ec,es,low,&dx,&dy);
            if(err){r[3]=err;continue;}
            for(int j=0;j<nr;j++){
                const double *t=regions+3*j;
                if(r[2]>t[2])continue;
                double a1=(x-t[0])*cos(DEG*(y+t[1])*.5),b1=y-t[1];
                double dist=MDEG*.001*sqrt(a1*a1+b1*b1);
                double *mn=r+4+3*j;
                if(dist<mn[0])mn[0]=dist;
                int bucket=(r[2]<=t[2]-90)?1:2;
                if(dist<mn[bucket])mn[bucket]=dist;
            }
            if(m==steps)continue;
            if(mid){
                err=flow(a,w,wave,h2,wc,ws,p2,q2,x+dx*dt*.5,y+dy*dt*.5,c,s,ec,es,low,&dx,&dy);
                if(err){r[2]+=h*.5;r[3]=err;continue;}
            }
            x+=dx*dt;y+=dy*dt;
            if(k>0){
                uint64_t state=seed+UINT64_C(0xd1342543de82ef95)*(uint64_t)m+UINT64_C(0x94d049bb133111eb)*(uint64_t)i;
                double mag=sd*sqrt(-2*log(uniform(&state)))/MDEG,angle=2*M_PI*uniform(&state);
                x+=mag*cos(angle)/cos(DEG*y);y+=mag*sin(angle);
            }
            if(r[1]<-25 && y>=-25) {
    double f=(-25-r[1])/(y-r[1]);
    double lon=r[0]+(x-r[0])*f;
    if(lon<70 && fabs(lon-55.5)*MDEG*cos(25*DEG)<=500000 && r[stride-1]<0)
     r[stride-1]=(m+f)*h;
   }
   r[0]=x;r[1]=y;
        }
    }
}
