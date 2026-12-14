#ifndef FLAPSEGMENT_H
#define FLAPSEGMENT_H
#include "../../flapcoastgeo/src/shore.h"
#ifdef __cplusplus
extern "C" {
#endif
/* Initialize once before threaded work. Returns zero on success. */
int coast_init(const char *shore_bin);
void coast_close(void);
/* Signed east longitude, north latitude, degrees. Earliest fraction of the
 * original segment touching GSHHG in [17,66] x [-37,-2]. +INFINITY for none.
 * NAN for nonfinite input, uninitialized data or invalid differences.
 * coast_hit_on accepts an existing read-only Shore without coast_init. */
double coast_hit_on(const Shore *s,double x0,double y0,double x1,double y1);
double coast_hit(double x0,double y0,double x1,double y1);
void coast_hits(size_t n,const double *x0,const double *y0,const double *x1,const double *y1,double *out);
#ifdef __cplusplus
}
#endif
#endif
