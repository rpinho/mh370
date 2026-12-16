from inspectfig import get
import sys,hashlib,numpy as np,csv
assert hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest()=='1c19b353562ff4cd3131e022fa07d07d6481e26a653fe19fe89bb5a6da520a49'
s=list(get(sys.argv[1]));rows=[]
for angle,first,last,yt,yb in [(301.61,350,368,547.902,425.759),(302.36,501,519,396.421,275.738)]:
 pts=[]
 for line,col in s[first:last+1]:
  assert col==[0,0,1]
  for x,y in line:
   if pts and abs(pts[-1][0]-x)<.01 and abs(pts[-1][1]-y)<.01:continue
   pts.append((x,y))
 X,Y=np.array(pts).T
 R=(X-146.397)*9000/(482.658-146.397)
 db=80+100*(yt-Y)/(yt-yb)
 print(angle,len(pts),R.min(),R.max(),np.min(np.diff(R)))
 for x in np.unique(X.round(2)):
  i=X.round(2)==x
  if not 4950<R[i].mean()<6550:continue
  rows.append(dict(angle=angle,km=round(R[i].mean(),2),n=sum(i),med=round(np.median(db[i]),4),lo=round(db[i].min(),4),hi=round(db[i].max(),4),lin=round(-10*np.log10(np.mean(10**(-db[i]/10))),4)))
with open('chart.csv','w')as f:
 w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
