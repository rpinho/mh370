from explore import *
import pyproj,shapely as sh
tr=pyproj.Transformer.from_crs(4326,'+proj=aeqd +lon_0=92 +lat_0=-35.35 +datum=WGS84 +units=m',always_xy=True)
def read_track():
 path=json.load(open('ncei_track.json'))['features'][0]['geometry']['paths']
 line=sh.MultiLineString([[tr.transform(*p) for p in s] for s in path])
 return sh.clip_by_rect(line,-200000,-200000,200000,200000)
line=read_track()
if __name__=='__main__':
 for name,m in [('unexplained',unexplained),('unexplainedNonSID',unexplained&add),('far1',unexplained&(base>1)),('far2',unexplained&(base>2)),('far3',unexplained&(base>3)),('far4',unexplained&(base>4))]:
  dst=sh.distance(line,sh.points(*tr.transform(X[m],Y[m])))/1000
  print(name,len(dst),p(dst),[(a,int((dst<a).sum())) for a in (3,5,8,10,15)])
  print(np.unique(S[m],return_counts=True),X[m].min(),X[m].max(),Y[m].min(),Y[m].max())
