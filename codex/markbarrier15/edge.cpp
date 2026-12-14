#include <vector>
#include <algorithm>
#include <cstdint>
using namespace std;
struct DS {
    vector<int> p;
    int add(bool boundary){
        int v=p.size();
        p.push_back(boundary?0:v);
        return v;
    }
    int root(int i){
        while(i!=p[i]){p[i]=p[p[i]];i=p[i];}
        return i;
    }
    void unite(int a,int b){
        a=root(a);b=root(b);
        if(a!=b)p[max(a,b)]=min(a,b);
    }
};
struct Interval {int x,end;};
struct Labels{
    int w,h,y=0;
    vector<Interval> spans;
    vector<int> offset;
    DS four,eight;
    int64_t hist[65536]={};
    Labels(int w,int h):w(w),h(h){four.add(true);eight.add(true);offset.push_back(0);}
    void feed(uint16_t *a,int rows){
        for(;rows--;y++,a+=w){
            int j=y?offset[y-1]:0;
            const int stop=offset[y];
            for(int x=0;x<w;){
                if(a[x]){hist[a[x]]++;x++;continue;}
                int l=x;
                while(x<w && !a[x])x++;
                hist[0]+=x-l;
                bool ext=(l==0||x==w||y==0||y==h-1);
                int id=four.add(ext);
                eight.add(ext);
                spans.push_back({l,x});
                while(j<stop && spans[j].end<l)j++;
                for(int k=j;k<stop && spans[k].x<=x;k++){
                    eight.unite(id,k+1);
                    if(spans[k].end>l && spans[k].x<x)four.unite(id,k+1);
                }
            }
            offset.push_back(spans.size());
        }
    }
};
extern "C" {
Labels *create(int w,int h){return new Labels(w,h);}
void feed(Labels *l,uint16_t *a,int n){l->feed(a,n);}
void finish(Labels *l){delete l;}
void histogram(Labels *l,int64_t *a){copy(l->hist,l->hist+65536,a);}
void lookup(Labels *l,int *row,int *col,int n,int *u,int *v){
    for(int i=0;i<n;i++){
        int y=row[i],x=col[i];
        int a=l->offset[y],b=l->offset[y+1],r=b;
        while(a<b){
            int m=(a+b)/2;
            if(l->spans[m].end<=x)a=m+1;
            else b=m;
        }
        u[i]=v[i]=0;
        if(a<r && l->spans[a].x<=x){
            u[i]=1+l->four.root(a+1);
            v[i]=1+l->eight.root(a+1);
        }
    }
}
}
