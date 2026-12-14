#include "coast_hit.h"
#include <assert.h>
int main(void){
 static Shore s;
 const char* name="../../flapcoastgeo/src/shore.bin";
 assert(shore_load(name,&s));
 assert(!coast_init(name));
 unsigned count=0;
 for(unsigned i=0;i<153344;i+=5){
  double* edge=s.seg[i];
  const double x=edge[0],y=edge[1];
  if(x<17||x>66||y< -37||y> -2)continue;
  double a=coast_hit_on(&s,x-.2,y+.05,x+.2,y-.05);
  double b=coast_hit(x-.2,y+.05,x+.2,y-.05);
  assert(isfinite(a)&&a==b&&a<=.50000001);
  count++;
 }
 printf("%u matching explicit and initialized queries\n",count);
 coast_close();
 return 0;
}
