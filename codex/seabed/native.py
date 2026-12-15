from compare import *
from collections import Counter
def test():
 pts=dict(targets)
 for row in csv.DictReader(open('global.csv')):
  if row['oi_extra_km']=='0' and int(row['rank'])<=5:
   pts['rank'+row['rank']]=(float(row['lon']),float(row['lat']))
 results=[]
 for i in range(4):
  r=Raster(i,0)
  counts=Counter(r.p[325].tolist())
  blank=([276],[276],[543,544],[543])[i]
  assert counts.most_common(1)[0][0] in blank
  for name,(x,y) in pts.items():
   j,k=r.xy(x,y)
   if not 0<=j<r.w or not 0<=k<r.h:
    results.append([name,layers[i],None,None,None,None]);continue
   jj,kk=j//512,k//512
   size=r.p[325][kk*r.cols+jj]
   def good(a,b):
    return r.p[325][b*r.cols+a] in blank
   adjacent=[good(a,b) for b in range(kk-1,kk+2) for a in range(jj-1,jj+2) if 0<=a<r.cols and 0<=b<(r.h+511)//512]
   results.append([name,layers[i],size,good(jj,kk),sum(adjacent),len(adjacent)])
 with open('tiles.csv','w') as f:
  w=csv.writer(f);w.writerow(['site','layer','compressed_bytes','modal_blank_size','modal_in3x3','available_in3x3']);w.writerows(results)
if __name__=='__main__':test()
