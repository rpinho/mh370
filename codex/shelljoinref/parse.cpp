#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cassert>
#include <cstring>
int main(){
 char buf[1024]; assert(fgets(buf,sizeof buf,stdin)); int last=0, count=0,n=0;
 while(fgets(buf,sizeof buf,stdin)){
  ++n;
  auto p=buf+1;
  int id=atoi(p);
  if(id!=last){assert(id==last+1 && (!last || count==309));count=0;last=id;}
  double vals[3];
  for(int k=0;k<3;k++){p=strchr(p,',')+2;char* end;vals[k]=strtod(p,&end); if(end==p){assert(strncmp(p,"NA",2)==0);vals[k]=NAN;}}
  p=strchr(p,',')+2;
  assert(atof(p)==1424822400+43200*count++);
  fwrite(vals,sizeof(double),3,stdout);
 }
 assert(last==50000 && count==309 && n==15450000);
}
