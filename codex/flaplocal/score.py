from run import *
def randomize(d):
 # two-sided exact sign flips on sum, meet-in-middle
 a,b=np.array_split(d,2)
 def sums(x):
  r=np.array([0.])
  for z in x:r=np.r_[r-z,r+z]
  return np.sort(r)
 l=sums(a);r=sums(b);limit=abs(d.sum())-1e-7
 if limit<=0:return 1.
 count=np.searchsorted(l,-limit-r,side='right').sum()+(len(l)-np.searchsorted(l,limit-r)).sum()
 return count/(len(l)*len(r))
def compare(rows,b,w,tag,choose):
 pairs=[]
 for h in rows:
  if h['model']!='H' or float(h['wind'])!=w or not choose(h):continue
  match=next((r for r in rows if r['model']==b and r['id']==h['id'] and float(r['wind'])==w),None)
  if match is None:continue
  a=[float(h['error']),float(match['error']),float(h['stationary']),float(h['refined_error']),float(match['refined_error'])]
  pairs.append([int(h['start'][:4])]+a)
 p=np.array(pairs)
 valid=np.isfinite(p).all(1)
 y,h,bv,s,h2,b2=p[valid].T
 d=h-bv
 years=np.unique(y)
 v=np.array([np.median(d[y==yr]) for yr in years])
 return dict(BRAN=b,wind=w,subset=tag,n=len(d),drops=int((~valid).sum()),years=len(years),H_median=np.median(h),B_median=np.median(bv),stationary=np.median(s),H_wins=int((d<0).sum()),B_wins=int((d>0).sum()),H_beats_fixed=int((h<s).sum()),B_beats_fixed=int((bv<s).sum()),paired_H_minus_B=np.median(d),flips=randomize(d),year_H_wins=int((v<0).sum()),year_B_wins=int((v>0).sum()),year_median=np.median(v),year_flips=randomize(v),refined_changes=int(np.sum((d<0)!=(h2<b2))),largest_gap=float(max(abs(d))))
def main():
 rows=list(csv.DictReader(open('predictions.csv')))
 out=[]
 for b in ('23','20'):
  for w in [.012,0.,.03]:
   for tag,choose in [('full',lambda r:True),('FMA',lambda r:r['start'][5:7] in ['02','03','04']),('March',lambda r:r['start'][5:7]=='03'),('gap6',lambda r:float(r['gap'])<=6),('recent',lambda r:r['start']>='2010'),('early',lambda r:r['start']<'2010')]:
    if b=='23' and tag in ['early','recent']:continue
    out.append(compare(rows,b,w,tag,choose))
 save('summary',out)
 yr=[]
 for b in ('23','20'):
  for year in sorted({r['start'][:4]for r in rows if r['model']==b}):
   yr.append(compare(rows,b,.012,year,lambda r:r['start'].startswith(year)))
 save('years',yr)
if __name__=='__main__':main()
