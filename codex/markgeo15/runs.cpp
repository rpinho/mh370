#include <vector>
#include <algorithm>
#include <cstdint>
#include <cmath>
using namespace std;

struct Blob {
    int root;
    int64_t count=0;
    long double sx=0,sy=0,sxx=0,syy=0,sxy=0;
    bool edge=false;
    int mark=0;

    void row(int x, int e, int y, int W,int H){
        int n=e-x;
        long double u=(x+e)*.5L, v=y+.5L;
        count+=n; sx+=n*u; sy+=n*v; sxx+=n*(u*u+n*(long double)n/12);
        syy+=n*(v*v+1.L/12); sxy+=n*u*v;
        edge|=(x==0||e==W||y==0||y==H-1);
    }
    void add(const Blob &a){
        count+=a.count;sx+=a.sx;sy+=a.sy;sxx+=a.sxx;syy+=a.syy;sxy+=a.sxy;
        edge|=a.edge;mark|=a.mark;
    }
};
struct Run{int start,end,id;};
struct Labels {
    int W,H,diag,y=0,n;
    const int *sites;
    vector<Blob> labels;
    vector<Run> last,cur;
    Labels(int w,int h,int d,int N,const int *P):W(w),H(h),diag(d),n(N),sites(P){}
    int find(int a) {
        while(labels[a].root!=a){
            a=labels[a].root=labels[labels[a].root].root;
        }
        return a;
    }
    void feed(const uint8_t *p){
        size_t j=0;
        for(int i=0;i<W;){
            if(p[i]){++i;continue;}
            int x=i;
            while(i<W&&!p[i])++i;
            while(j<last.size()&&last[j].end+diag<=x)++j;
            int id=-1;
            for(size_t t=j;t<last.size()&&last[t].start<i+diag;++t) {
                int b=find(last[t].id);
                if(id<0){id=b;continue;}
                if(id==b)continue;
                if(labels[id].count<labels[b].count)swap(id,b);
                labels[id].add(labels[b]);labels[b].root=id;
            }
            if(id<0){id=int(labels.size()); labels.push_back(Blob{id});}
            labels[id].row(x,i,y,W,H);
            for(int a=0;a<n;++a)if(sites[a*2]==y && x<=sites[2*a+1]&&sites[2*a+1]<i)
                labels[id].mark|=1<<a;
            cur.push_back({x,i,id});
        }
        ++y;last.swap(cur);cur.clear();
    }
};
extern "C" Labels *start(int w,int h,int d,int n,const int *sites){return new Labels(w,h,d,n,sites);}
extern "C" int feed(Labels *l,const uint8_t *p,int rows){
    for(int y=0;y<rows;++y)l->feed(p+size_t(y)*l->W);
    return int(l->labels.size());
}
extern "C" int finish(Labels *l,double *out){
    int n=0;
    for(int a=0;a<int(l->labels.size());++a){
        auto &b=l->labels[a];
        if(b.root!=a)continue;
        long double x=b.sx/b.count,y=b.sy/b.count;
        *out++=b.count; *out++=b.edge; *out++=b.mark;
        *out++=x; *out++=y;
        *out++=b.sxx/b.count-x*x; *out++=b.syy/b.count-y*y; *out++=b.sxy/b.count-x*y;
        ++n;
    }
    delete l;
    return n;
}
