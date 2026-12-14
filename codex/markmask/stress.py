from analytic import *
def impact(v,hold,r_m,single='either',eps=0,mode='mid'):
 sets=coarse(v+2*eps/1852,hold)
 i,j,a,b=sets.T
 def terms(ix,p,used):
  A=dist[ix,p]-eps/1852;B=dist[ix+1,p]-eps/1852
  X=C[ix,p]
  if mode=='mid':
   return extremum(A,B,X,v,hold,r_m/1852 if used else 10000)
  if mode=='excess':
   # d >= (A+B-L)/2, with L bounded by maximum detour over the chord
   raised=(A+B-ell(J[ix],J[ix+1])-r_m/1852)/2 if used else 0
   # a static lower bound folded in via shifting constant from all three cones and clipping at 0
   return [q+raised/U for q in extremum(A-raised,B-raised,X,v,hold,10000)]
 x,y,_=terms(i,a,single!='second');z,_,w=terms(j,b,single!='first')
 val=np.minimum(65-x-z,j-i-y-w)-33-T[a,b]/U
 return val.max()
def main():
 for mode in ['mid','excess']:
  for kind in ['first','second','either']:
   for err in [0,300]:
    def score(m):return impact(15,1/3,m,kind,err,mode)
    if score(0)>0:print(mode,kind,err,'none');continue
    if score(30000)<0:print(mode,kind,err,'infeasible');continue
    r=brentq(score,0,30000)
    print(mode,kind,err,'must exceed',int(r),'meters')
if __name__=='__main__':main()
