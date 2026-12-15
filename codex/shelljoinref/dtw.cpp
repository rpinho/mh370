#include <algorithm>
#include <cmath>
extern "C" void dtw(int count, int n, int r, const double *a, const double *iso, double *out) {
    double u[156],v[156];
    for (int k=0;k<count;k++,a+=n) {
        auto prev=u, now=v;
        std::fill(prev,prev+n+1,INFINITY);
        prev[0]=0;
        for (int i=1;i<=n;i++) {
            int lo=std::max(i-r,1), hi=std::min(i+r,n);
            now[lo-1]=INFINITY;
            if(hi<n)now[hi+1]=INFINITY;
            for(int j=lo;j<=hi;j++){
                double x=a[i-1]-iso[j-1];
                now[j]=x*x+std::min({now[j-1],prev[j],prev[j-1]});
            }
            std::swap(prev,now);
        }
        out[k]=std::sqrt(prev[n]);
    }
}
